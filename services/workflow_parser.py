
from pathlib import PurePosixPath
from typing import Any


MODEL_INPUTS = (
    "ckpt_name",
    "unet_name",
    "model_name",
    "diffusion_model",
)

SAMPLER_INPUTS = (
    "seed",
    "noise_seed",
    "steps",
    "cfg",
    "sampler_name",
    "scheduler",
    "denoise",
    "add_noise",
    "start_at_step",
    "end_at_step",
    "return_with_leftover_noise",
)

LATENT_INPUTS = (
    "width",
    "height",
    "batch_size",
    "length",
    "num_frames",
)


def get_title(node: dict) -> str:
    return node.get("_meta", {}).get(
        "title",
        node.get("class_type", "Unknown"),
    )


def get_model_family(models: list[dict]) -> str:
    names = " ".join(
        model["filename"].lower()
        for model in models
    )

    if "wan" in names:
        return "Wan"

    if "flux" in names:
        return "FLUX"

    if any(
        name in names
        for name in (
            "sdxl",
            "sd_xl",
            "juggernautxl",
            "pony",
            "realvisxl",
        )
    ):
        return "SDXL"

    return "Unknown"


def get_task(workflow: dict) -> str:
    classes = {
        node.get("class_type", "").lower()
        for node in workflow.values()
        if isinstance(node, dict)
    }

    if any(
        "imagetovideo" in name
        for name in classes
    ):
        return "image-to-video"

    if any(
        "texttovideo" in name
        or "emptyhunyuanlatentvideo" in name
        or "emptywanlatentvideo" in name
        for name in classes
    ):
        return "text-to-video"

    if any(
        "video" in name
        for name in classes
    ):
        return "video-generation"

    if (
        "loadimage" in classes
        and "vaeencode" in classes
        and "emptylatentimage" not in classes
    ):
        return "image-to-image"

    if "emptylatentimage" in classes:
        return "text-to-image"

    return "unknown"


def get_linked_node(
    workflow: dict,
    link: Any,
) -> dict:

    if not isinstance(link, list) or len(link) != 2:
        return {}

    node = workflow.get(str(link[0]), {})

    return node if isinstance(node, dict) else {}


def get_linked_text(
    workflow: dict,
    link: Any,
) -> str | None:

    visited = set()

    while isinstance(link, list) and len(link) == 2:

        node_id = str(link[0])

        if node_id in visited:
            return None

        visited.add(node_id)

        node = get_linked_node(workflow, link)
        inputs = node.get("inputs", {})

        text = inputs.get("text")

        if isinstance(text, str):
            return text.strip()

        link = inputs.get("conditioning")

    return None



def parse_custom_sampler(
    workflow: dict,
    inputs: dict,
) -> dict:

    result = {}

    linked_inputs = (
        "noise",
        "guider",
        "sampler",
        "sigmas",
    )

    for key in linked_inputs:

        node = get_linked_node(
            workflow,
            inputs.get(key),
        )

        node_inputs = node.get("inputs", {})

        for parameter in SAMPLER_INPUTS:

            value = node_inputs.get(parameter)

            if isinstance(
                value, (str, int, float, bool)
            ):
                result[parameter] = value

        model_link = node_inputs.get("model")

        if (
            isinstance(model_link, list)
            and len(model_link) == 2
        ):
            result["model_node_id"] = str(
                model_link[0]
            )

        for prompt_type in ("positive", "negative"):

            text = get_linked_text(
                workflow,
                node_inputs.get(prompt_type),
            )

            if text is not None:
                result[f"{prompt_type}_prompt"] = text

    return result



def parse_workflow(workflow: dict) -> dict:

    models = []
    samplers = []
    latents = []
    loras = []
    text_encoders = []
    vaes = []

    for node_id, node in workflow.items():

        if not isinstance(node, dict):
            continue

        class_type = node.get("class_type", "")
        inputs = node.get("inputs", {})
        title = get_title(node)

        if not isinstance(inputs, dict):
            continue

        # Model loaders
        for key in MODEL_INPUTS:
            filename = inputs.get(key)

            if isinstance(filename, str) and filename:
                models.append({
                    "node_id": node_id,
                    "class_type": class_type,
                    "title": title,
                    "filename": filename,
                })

        # Sampling stages
        if (
            "ksampler" in class_type.lower()
            or "samplercustom" in class_type.lower()
        ):
            sampler = {
                "node_id": node_id,
                "class_type": class_type,
                "title": title,
            }

            for key in SAMPLER_INPUTS:
                value = inputs.get(key)

                if isinstance(
                    value, (str, int, float, bool)
                ):
                    sampler[key] = value

            model_link = inputs.get("model")

            if (
                isinstance(model_link, list)
                and len(model_link) == 2
            ):
                sampler["model_node_id"] = str(
                    model_link[0]
                )

            positive = get_linked_text(
                workflow,
                inputs.get("positive"),
            )

            negative = get_linked_text(
                workflow,
                inputs.get("negative"),
            )

            if positive is not None:
                sampler["positive_prompt"] = positive

            if negative is not None:
                sampler["negative_prompt"] = negative

            if "samplercustom" in class_type.lower():
                sampler.update(
                    parse_custom_sampler(
                        workflow,
                        inputs,
                    )
                )

            samplers.append(sampler)

        # Latent dimensions
        if any(key in inputs for key in LATENT_INPUTS):

            latent = {
                "node_id": node_id,
                "class_type": class_type,
                "title": title,
            }

            for key in LATENT_INPUTS:
                value = inputs.get(key)

                if isinstance(value, int):
                    latent[key] = value

            if len(latent) > 3:
                latents.append(latent)

        # Text encoders
        clip_name = inputs.get("clip_name")

        if isinstance(clip_name, str):

            text_encoders.append({
                "node_id": node_id,
                "filename": clip_name,
                "type": inputs.get("type"),
                "device": inputs.get("device"),
            })

        # VAE loaders
        vae_name = inputs.get("vae_name")

        if isinstance(vae_name, str):

            vaes.append({
                "node_id": node_id,
                "filename": vae_name,
            })

        # LoRA loaders
        lora_name = inputs.get("lora_name")

        if isinstance(lora_name, str):
            loras.append({
                "node_id": node_id,
                "filename": lora_name,
                "strength_model": inputs.get(
                    "strength_model"
                ),
                "strength_clip": inputs.get(
                    "strength_clip"
                ),
            })

    unique_models = list(dict.fromkeys(
        model["filename"]
        for model in models
    ))

    model_family = get_model_family(models)

    model_name = (
        PurePosixPath(
            unique_models[0].replace("\\", "/")
        ).stem
        if unique_models
        else "Unknown"
    )

    return {
        "source": "comfyui",
        "model_family": model_family,
        "model_name": model_name,
        "task": get_task(workflow),
        "model_files": unique_models,
        "models": models,
        "samplers": samplers,
        "latents": latents,
        "loras": loras,
        "workflow": workflow,
        "text_encoders": text_encoders,
        "vaes": vaes,
    }
