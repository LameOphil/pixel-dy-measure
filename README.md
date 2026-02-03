# Distance Measure

An interactive image measurement tool that allows you to measure vertical pixel distances (dY) between two points in images using OpenCV.

## Features

- Click-based measurement interface
- Navigate through multiple images in a folder
- Visual measurement overlay with distance annotation
- Save annotated images to a subfolder
- Supports common image formats: JPG, JPEG, PNG, BMP, TIF, TIFF

## Requirements

- Python 3.x
- OpenCV (`cv2`)

## Installation

```bash
pip install opencv-python
```

## Usage

Run the script with a path to an image or folder:

```bash
python measure_line.py /path/to/image.jpg
python measure_line.py /path/to/folder
python measure_line.py  # uses current directory
```

## Controls

| Key | Action |
|-----|--------|
| **Click** | Set start point, then end point |
| `r` | Reset current measurement |
| `s` | Save image with measurement |
| `n` | Next image |
| `p` | Previous image |
| `q` / `Esc` | Quit |

## Output

- Measurements display the vertical distance (DY) in pixels
- Saved images are stored in a `distance/` subfolder with `_distance` suffix

## Sign Convention

DY is calculated as `start_y - end_y`:

| Sign | Meaning |
|------|---------|
| **+** (positive) | End point is **above** the start point |
| **-** (negative) | End point is **below** the start point |
