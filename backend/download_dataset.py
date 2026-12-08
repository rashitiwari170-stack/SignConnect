
from huggingface_hub import snapshot_download

print("Downloading SignConnect dataset...")

snapshot_download(
    repo_id="Angirekula/isl-isolated-40words",
    repo_type="dataset",
    local_dir="dataset/videos",
    allow_patterns=[
        "hello/*",
        "sorry/*",
        "thank_you/*",
        "goodbye/*",
        "okay/*",
        "help/*"
    ]
)

print("Selected gesture videos downloaded successfully!")
