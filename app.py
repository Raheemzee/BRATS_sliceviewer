import os
import uuid
import numpy as np
import nibabel as nib
from flask import Flask, render_template, request, jsonify, send_from_directory
from werkzeug.utils import secure_filename
from PIL import Image

UPLOAD_FOLDER = "uploads"
PROCESSED_FOLDER = "processed"

os.makedirs(UPLOAD_FOLDER, exist_ok=True)
os.makedirs(PROCESSED_FOLDER, exist_ok=True)

app = Flask(__name__)


def normalize(vol):
    vol = vol.astype(np.float32)
    vol -= np.min(vol)
    vol /= (np.max(vol) + 1e-8)
    return (vol * 255).astype(np.uint8)


def load_nifti(path):
    return nib.load(path).get_fdata()


def save_view(volume, mask, axis, prefix, out_dir):
    overlay, plain = [], []

    vol = np.moveaxis(volume, axis, 0)
    msk = np.moveaxis(mask, axis, 0)

    for i in range(vol.shape[0]):
        base = vol[i]
        m = msk[i]

        p = Image.fromarray(base)
        p_name = f"{prefix}_plain_{i}.png"
        p.save(os.path.join(out_dir, p_name))
        plain.append(f"/slice/{os.path.basename(out_dir)}/{p_name}")

        rgb = np.stack([base, base, base], axis=-1)
        rgb[m > 0] = [255, 0, 0]

        o = Image.fromarray(rgb.astype(np.uint8))
        o_name = f"{prefix}_overlay_{i}.png"
        o.save(os.path.join(out_dir, o_name))
        overlay.append(f"/slice/{os.path.basename(out_dir)}/{o_name}")

    return {"overlay": overlay, "plain": plain}


@app.route("/")
def index():
    return render_template("index.html")


@app.route("/upload", methods=["POST"])
def upload():
    files = request.files.getlist("files")

    flair, seg = None, None

    for f in files:
        name = f.filename.lower()
        path = os.path.join(UPLOAD_FOLDER, secure_filename(f.filename))
        f.save(path)

        if "flair" in name:
            flair = path
        elif "seg" in name:
            seg = path

    if not flair or not seg:
        return jsonify({"error": "Upload FLAIR + SEG"})

    img = normalize(load_nifti(flair))
    mask = (load_nifti(seg) > 0).astype(np.uint8)

    out_id = str(uuid.uuid4())
    out_dir = os.path.join(PROCESSED_FOLDER, out_id)
    os.makedirs(out_dir, exist_ok=True)

    return jsonify({
        "axial": save_view(img, mask, 2, "axial", out_dir),
        "sagittal": save_view(img, mask, 0, "sagittal", out_dir),
        "coronal": save_view(img, mask, 1, "coronal", out_dir)
    })


@app.route("/slice/<folder>/<filename>")
def serve_slice(folder, filename):
    return send_from_directory(os.path.join(PROCESSED_FOLDER, folder), filename)

app.config['MAX_CONTENT_LENGTH'] = 200 * 1024 * 1024  # 200MB


if __name__ == "__main__":
    import os
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port)