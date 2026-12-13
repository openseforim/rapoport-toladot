"""Page map of the archive.org scan toladotkerakh1el12rapo (Rapoport, Toladot, Warsaw 1913; 484 images).

The scan has the two pages of every opening in the wrong order (the odd page before the even page), so the
image number of the viewer (https://archive.org/details/toladotkerakh1el12rapo/page/nN) and the printed page
do not rise together. Read from the running heads of the OCR text for images 15 to 139, and seen in the viewer
for n15 (the first page of the biography, p. 9, no number printed) and n16 (p. VIII), 13-Dec-2026:

    odd image n   -> printed page n - 6
    even image n  -> printed page n - 8

Preface "To the reader": pp. V-VIII = images 11, 14, 13, 16. Biography of Nathan of Rome: main text pp. 9-18
(images 15, 18, 17, 20, 19, 22, 21, 24, 23, 26); the notes start on p. 18 and end on p. 127 (image 133).
The rule was not checked for the rest of the volume (Saadia Gaon starts near image 135)."""

ITEM = "toladotkerakh1el12rapo"


def image_of(page):
    """Viewer image number of a printed page (Arabic numbers, 8 and up)."""
    return page + 6 if page % 2 else page + 8


def page_of(n):
    return n - 6 if n % 2 else n - 8


def viewer_url(page):
    return f"https://archive.org/details/{ITEM}/page/n{image_of(page)}/mode/1up"


def image_url(page, width=900):
    return f"https://archive.org/download/{ITEM}/page/n{image_of(page)}_w{width}.jpg"


if __name__ == "__main__":
    for p in range(9, 128):
        assert page_of(image_of(p)) == p
    print("pp. 9-127: images", image_of(9), "to", max(image_of(p) for p in range(9, 128)))
