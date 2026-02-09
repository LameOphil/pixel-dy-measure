import math
import sys
from pathlib import Path

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont


class LineMeasureApp:
    IMAGE_EXTENSIONS = {".jpg", ".jpeg", ".png", ".bmp", ".tif", ".tiff"}

    def __init__(self, path: str):
        self.window_name = "Line measure | click start → click end | r=reset | s=save | n=next | p=prev | q=quit"

        # Load all images from folder
        input_path = Path(path)
        if input_path.is_dir():
            folder = input_path
        else:
            folder = input_path.parent

        self.image_paths = sorted(
            [f for f in folder.iterdir() if f.suffix.lower() in self.IMAGE_EXTENSIONS]
        )

        if not self.image_paths:
            raise FileNotFoundError(f"No images found in: {folder}")

        # Start at the given image or first image
        if input_path.is_file() and input_path in self.image_paths:
            self.current_idx = self.image_paths.index(input_path)
        else:
            self.current_idx = 0

        self.load_current_image()

        cv2.namedWindow(self.window_name, cv2.WINDOW_NORMAL)
        cv2.setMouseCallback(self.window_name, self.on_mouse)

    def load_current_image(self):
        """Load the image at current_idx."""
        self.image_path = self.image_paths[self.current_idx]
        self.original = cv2.imread(str(self.image_path), cv2.IMREAD_COLOR)
        if self.original is None:
            raise FileNotFoundError(f"Could not read image: {self.image_path}")
        self.img = self.original.copy()
        self.start_pt = None
        self.end_pt = None
        print(
            f"[{self.current_idx + 1}/{len(self.image_paths)}] {self.image_path.name}"
        )

    def next_image(self):
        """Go to next image."""
        if self.current_idx < len(self.image_paths) - 1:
            self.current_idx += 1
            self.load_current_image()

    def prev_image(self):
        """Go to previous image."""
        if self.current_idx > 0:
            self.current_idx -= 1
            self.load_current_image()

    def reset(self):
        self.img = self.original.copy()
        self.start_pt = None
        self.end_pt = None

    def save_image(self):
        """Save the image to a 'distance' subfolder with '_distance' suffix."""
        output_dir = self.image_path.parent / "distance"
        output_dir.mkdir(exist_ok=True)

        new_name = f"{self.image_path.stem}_distance{self.image_path.suffix}"
        output_path = output_dir / new_name

        cv2.imwrite(str(output_path), self.img)
        print(f"Saved: {output_path}")

    @staticmethod
    def pixel_distance(p1, p2) -> float:
        return math.hypot(p2[0] - p1[0], p2[1] - p1[1])

    def draw_measurement(self):
        p1, p2 = self.start_pt, self.end_pt

        # Clean line only
        cv2.line(self.img, p1, p2, (255, 0, 255), 2)

        dy = p1[1] - p2[1]
        text = f"ΔY {dy:+.2f} px"

        # Position text to the right of the end point
        offset = 30  # px away from end point to avoid overlap
        tx = p2[0] + offset
        ty = p2[1]

        # Use PIL to render Unicode text
        font_size = 28
        try:
            # Try system fonts that support Unicode
            font = ImageFont.truetype("/System/Library/Fonts/Helvetica.ttc", font_size)
        except OSError:
            try:
                font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", font_size)
            except OSError:
                font = ImageFont.load_default()

        # Convert OpenCV image to PIL
        img_pil = Image.fromarray(cv2.cvtColor(self.img, cv2.COLOR_BGR2RGB))
        draw = ImageDraw.Draw(img_pil)

        # Get text bounding box
        bbox = draw.textbbox((0, 0), text, font=font)
        tw, th = bbox[2] - bbox[0], bbox[3] - bbox[1]

        # Draw background rectangle
        padding = 4
        draw.rectangle(
            [tx - padding, ty - th - padding, tx + tw + padding, ty + padding],
            fill=(0, 0, 0),
        )

        # Draw text
        draw.text((tx, ty - th), text, font=font, fill=(255, 255, 255))

        # Convert back to OpenCV
        self.img = cv2.cvtColor(np.array(img_pil), cv2.COLOR_RGB2BGR)

        print(f"ΔY: {dy:+.2f} px")

    def on_mouse(self, event, x, y, flags, param):
        if event != cv2.EVENT_LBUTTONDOWN:
            return

        if self.start_pt is None:
            self.reset()
            self.start_pt = (x, y)
        elif self.end_pt is None:
            self.end_pt = (x, y)
            self.draw_measurement()
        else:
            self.reset()
            self.start_pt = (x, y)

    def run(self):
        while True:
            cv2.imshow(self.window_name, self.img)
            key = cv2.waitKey(20) & 0xFF

            if key in (27, ord("q")):
                break
            if key == ord("r"):
                self.reset()
            if key == ord("s"):
                self.save_image()
            if key == ord("n"):
                self.next_image()
            if key == ord("p"):
                self.prev_image()

        cv2.destroyAllWindows()


def main():
    path = sys.argv[1] if len(sys.argv) > 1 else "."
    LineMeasureApp(path).run()


if __name__ == "__main__":
    main()
