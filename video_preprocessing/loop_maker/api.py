import os

import torch
from flask import Flask, jsonify, request, send_file
from werkzeug.utils import secure_filename

from loop_maker import loop_maker
from options import get_args

app = Flask(__name__)
app.config.from_object("config")

SAVE_NAMES = {"loopVideo": "loop_video.mp4"}


def save_request_file(file_key, req_files):
    if file_key not in req_files:
        raise NameError("No {} part in post request".format(file_key))
    target_file = req_files[file_key]
    if target_file.filename == "":
        raise ValueError("No selected file for {} part".format(file_key))
    if target_file:
        save_name = secure_filename(SAVE_NAMES[file_key])
        save_path = os.path.join(app.config["UPLOAD_FOLDER"], save_name)
        target_file.save(save_path)
        return save_path


@app.route("/", methods=["POST"])
def loopmaker_api():
    try:
        input_video = save_request_file("loopVideo", request.files)  # mp4 file
        basename = os.path.basename(input_video)
        base, ext = os.path.splitext(basename)
        # out_path = os.path.join("temp", app.config["OUTPUT_FILENAME"])
        # out_path = os.path.join('temp', base + '_loop_interpolate' + ext)

        args = get_args(input_video)
        args.output_dir = "temp"
        out_path = loop_maker(args)
    except (ValueError, RuntimeError, NameError) as e:
        return (
            jsonify(
                {
                    "error": {
                        "type": type(e),
                        "message": e,
                    }
                }
            ),
            400,
        )

    return send_file(
        out_path,
        as_attachment=True,
        attachment_filename=app.config["OUTPUT_FILENAME"],
        mimetype="video/mp4",
    )


if __name__ == "__main__":
    app.run(
        host=app.config["HOST"], port=int(os.environ.get("PORT", app.config["PORT"]))
    )
