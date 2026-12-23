
import unittest

from services.workflow_parser import parse_workflow


class TestWorkflowParser(unittest.TestCase):

    def setUp(self):
        self.workflow = {
            "1": {
                "class_type": "CheckpointLoaderSimple",
                "inputs": {
                    "ckpt_name": "juggernautXL.safetensors",
                },
            },
            "2": {
                "class_type": "EmptyLatentImage",
                "inputs": {
                    "width": 768,
                    "height": 1344,
                    "batch_size": 1,
                },
            },
            "3": {
                "class_type": "CLIPTextEncode",
                "inputs": {
                    "text": "A cinematic portrait",
                },
            },
            "4": {
                "class_type": "CLIPTextEncode",
                "inputs": {
                    "text": "blurry, low quality",
                },
            },
            "5": {
                "class_type": "KSampler",
                "inputs": {
                    "seed": 42,
                    "steps": 30,
                    "cfg": 8.0,
                    "sampler_name": "euler",
                    "scheduler": "normal",
                    "model": ["1", 0],
                    "positive": ["3", 0],
                    "negative": ["4", 0],
                    "latent_image": ["2", 0],
                },
            },
        }

    def test_model_detection(self):
        result = parse_workflow(self.workflow)

        self.assertEqual(result["model_family"], "SDXL")
        self.assertEqual(
            result["model_name"],
            "juggernautXL",
        )

    def test_task_detection(self):
        result = parse_workflow(self.workflow)

        self.assertEqual(result["task"], "text-to-image")

    def test_latent_dimensions(self):
        result = parse_workflow(self.workflow)

        latent = result["latents"][0]

        self.assertEqual(latent["width"], 768)
        self.assertEqual(latent["height"], 1344)
        self.assertEqual(latent["batch_size"], 1)

    def test_sampler_parameters(self):
        result = parse_workflow(self.workflow)

        sampler = result["samplers"][0]

        self.assertEqual(sampler["seed"], 42)
        self.assertEqual(sampler["steps"], 30)
        self.assertEqual(sampler["cfg"], 8.0)
        self.assertEqual(sampler["sampler_name"], "euler")
        self.assertEqual(sampler["scheduler"], "normal")

    def test_prompt_extraction(self):
        result = parse_workflow(self.workflow)

        sampler = result["samplers"][0]

        self.assertEqual(
            sampler["positive_prompt"],
            "A cinematic portrait",
        )

        self.assertEqual(
            sampler["negative_prompt"],
            "blurry, low quality",
        )

    def test_duplicate_model_files(self):
        self.workflow["6"] = {
            "class_type": "CheckpointLoaderSimple",
            "inputs": {
                "ckpt_name": "juggernautXL.safetensors",
            },
        }

        result = parse_workflow(self.workflow)

        self.assertEqual(len(result["models"]), 2)
        self.assertEqual(len(result["model_files"]), 1)

    def test_multiple_samplers(self):
        self.workflow["6"] = {
            "class_type": "KSamplerAdvanced",
            "inputs": {
                "steps": 30,
                "start_at_step": 20,
                "end_at_step": 10000,
                "noise_seed": 0,
                "add_noise": "disable",
            },
        }

        result = parse_workflow(self.workflow)

        self.assertEqual(len(result["samplers"]), 2)

        self.assertEqual(
            result["samplers"][1]["start_at_step"],
            20,
        )

    def test_lora_detection(self):
        self.workflow["6"] = {
            "class_type": "LoraLoader",
            "inputs": {
                "lora_name": "cinematic.safetensors",
                "strength_model": 0.8,
                "strength_clip": 0.6,
            },
        }

        result = parse_workflow(self.workflow)

        self.assertEqual(len(result["loras"]), 1)

        self.assertEqual(
            result["loras"][0]["filename"],
            "cinematic.safetensors",
        )

    def test_wan_detection(self):
        workflow = {
            "1": {
                "class_type": "UNETLoader",
                "inputs": {
                    "unet_name": "wan2.2_i2v_14B_fp8.safetensors",
                },
            },
            "2": {
                "class_type": "WanImageToVideo",
                "inputs": {
                    "width": 480,
                    "height": 832,
                    "length": 81,
                },
            },
        }

        result = parse_workflow(workflow)

        self.assertEqual(result["model_family"], "Wan")
        self.assertEqual(result["task"], "image-to-video")
        self.assertEqual(result["latents"][0]["length"], 81)

    def test_empty_workflow(self):
        result = parse_workflow({})

        self.assertEqual(result["model_name"], "Unknown")
        self.assertEqual(result["model_family"], "Unknown")
        self.assertEqual(result["task"], "unknown")
        self.assertEqual(result["samplers"], [])
        self.assertEqual(result["models"], [])

    def test_original_workflow_preserved(self):
        result = parse_workflow(self.workflow)

        self.assertEqual(result["workflow"], self.workflow)

    
    def test_flux_custom_sampler(self):

        workflow = {
            "75:1": {
                "class_type": "UNETLoader",
                "inputs": {
                    "unet_name": (
                        "flux-2-klein-base-9b-fp8.safetensors"
                    ),
                },
            },
            "75:2": {
                "class_type": "RandomNoise",
                "inputs": {
                    "noise_seed": 123456,
                },
            },
            "75:3": {
                "class_type": "Flux2Scheduler",
                "inputs": {
                    "steps": 20,
                },
            },
            "75:4": {
                "class_type": "KSamplerSelect",
                "inputs": {
                    "sampler_name": "euler",
                },
            },
            "75:5": {
                "class_type": "CLIPTextEncode",
                "inputs": {
                    "text": "A cinematic portrait",
                },
            },
            "75:6": {
                "class_type": "ReferenceLatent",
                "inputs": {
                    "conditioning": ["75:5", 0],
                },
            },
            "75:7": {
                "class_type": "CFGGuider",
                "inputs": {
                    "cfg": 5.0,
                    "model": ["75:1", 0],
                    "positive": ["75:6", 0],
                },
            },
            "75:8": {
                "class_type": "SamplerCustomAdvanced",
                "inputs": {
                    "noise": ["75:2", 0],
                    "sigmas": ["75:3", 0],
                    "sampler": ["75:4", 0],
                    "guider": ["75:7", 0],
                },
            },
        }

        result = parse_workflow(workflow)

        sampler = next(
            sampler
            for sampler in result["samplers"]
            if sampler["class_type"]
            == "SamplerCustomAdvanced"
        )

        self.assertEqual(result["model_family"], "FLUX")
        self.assertEqual(sampler["noise_seed"], 123456)
        self.assertEqual(sampler["steps"], 20)
        self.assertEqual(sampler["cfg"], 5.0)
        self.assertEqual(sampler["sampler_name"], "euler")
        self.assertEqual(sampler["model_node_id"], "75:1")

        self.assertEqual(
            sampler["positive_prompt"],
            "A cinematic portrait",
        )

    def test_text_encoder_and_vae(self):

        workflow = {
            "1": {
                "class_type": "CLIPLoader",
                "inputs": {
                    "clip_name": "qwen_3_8b_fp8mixed.safetensors",
                    "type": "flux2",
                    "device": "default",
                },
            },
            "2": {
                "class_type": "VAELoader",
                "inputs": {
                    "vae_name": "full_encoder_small_decoder.safetensors",
                },
            },
        }

        result = parse_workflow(workflow)

        self.assertEqual(len(result["text_encoders"]), 1)
        self.assertEqual(len(result["vaes"]), 1)

        self.assertEqual(
            result["text_encoders"][0]["filename"],
            "qwen_3_8b_fp8mixed.safetensors",
        )

        self.assertEqual(
            result["text_encoders"][0]["type"],
            "flux2",
        )

        self.assertEqual(
            result["vaes"][0]["filename"],
            "full_encoder_small_decoder.safetensors",
        )

    def test_circular_conditioning_reference(self):

        workflow = {
            "1": {
                "class_type": "ReferenceLatent",
                "inputs": {
                    "conditioning": ["2", 0],
                },
            },
            "2": {
                "class_type": "ReferenceLatent",
                "inputs": {
                    "conditioning": ["1", 0],
                },
            },
            "3": {
                "class_type": "KSampler",
                "inputs": {
                    "positive": ["1", 0],
                },
            },
        }

        result = parse_workflow(workflow)

        self.assertNotIn(
            "positive_prompt",
            result["samplers"][0],
        )


if __name__ == "__main__":
    unittest.main()
