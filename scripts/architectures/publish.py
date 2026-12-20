"""Export diagrams locally. Only publish on explicit --publish."""
import argparse
import subprocess
from pathlib import Path
from PIL import Image

root = Path(__file__).resolve().parents[2]
diagrams = root / "frontend/impress/architectures/diagrams"
p = argparse.ArgumentParser(description=__doc__)
p.add_argument("files", nargs="*", type=Path, help="Defaults to all .drawio files in the local diagrams folder")
p.add_argument("--category", choices=["mlops","networking","devops","security","generative-ai","data","cloud"], default="mlops")
p.add_argument("--case", choices=["skin-cancer","kit-digital","hackathon","brar","checkmk",
                               "aws-config-banking","packer-red-hat-ami","sap-sales-forecast","serverless-landing-zone","hybrid-data-lake","pharma-forecasting"])
p.add_argument("--page", type=int, default=1, help="Page number starting at 1")
p.add_argument("--name", help="Stable image filename without extension, for one diagram")
p.add_argument("--description", default="", help="Short English description (ASCII)")
p.add_argument("--publish", action="store_true", help="Upload to the public gallery, replacing matching filenames")
args = p.parse_args()
files = args.files or sorted(diagrams.glob("*.drawio"))
if not files or args.page < 1:
    p.error("Provide at least one diagram and a valid page number")
if args.name and (len(files) != 1 or Path(args.name).name != args.name):
    p.error("--name requires one source and a filename without directories")
if args.description and not args.description.isascii():
    p.error("Use ASCII for S3 metadata")
folder = Path("images/architectures") / args.category / (args.case or "")
for source in files:
    if source.name.startswith("."):
        continue
    if not source.is_file():
        p.error(str(source)+" not found")
    file = source
    if source.suffix.lower() == ".drawio":
        dest = root / "artifacts/architecture-exports"
        dest.mkdir(exist_ok=True, parents=True)
        suffix = "" if args.page == 1 else "-page-"+str(args.page)
        file = dest / (source.stem+suffix+".png")
        subprocess.run(["/Applications/draw.io.app/Contents/MacOS/draw.io","--export","--format","png",
                        "--width","4800","--border","24","--page-index",str(args.page),
                        "--output",str(file.resolve()),str(source.resolve())],check=True)
    if file.suffix.lower() not in {".png",".jpg",".jpeg",".webp"}:
        p.error("Use .drawio, PNG, JPEG or WebP")
    with Image.open(file) as im:
        if im.width*im.height > 40000000 or file.stat().st_size>30*1024**2:
            p.error("Maximum 40 megapixels and 30 MiB")
        im.verify()
    filename = args.name+file.suffix if args.name else file.name
    key = "use_cases/brar/"+(folder/filename).as_posix()
    print(file, "->", key)
    if args.publish:
        import boto3
        boto3.client("s3",region_name="eu-west-1").upload_file(
            str(file),"xs-tf-euw1-saga-training-artifacts-df-dev",key,
            ExtraArgs={"Metadata":{"description":args.description},"ContentType":Image.MIME[im.format]})
