"""
QR code generation service.

Saves QR images locally in uploads/qr_codes/.
"""

from pathlib import Path

import qrcode


def generate_qr_code_image(data: str, output_path: Path) -> str:
    """
    Create a QR code PNG image containing the given data.

    Returns the saved file path as a string.
    """
    output_path.parent.mkdir(parents=True, exist_ok=True)

    qr = qrcode.QRCode(
        version=1,
        error_correction=qrcode.constants.ERROR_CORRECT_M,
        box_size=10,
        border=4,
    )
    qr.add_data(data)
    qr.make(fit=True)

    image = qr.make_image(fill_color="black", back_color="white")
    image.save(output_path)

    return str(output_path).replace("\\", "/")
