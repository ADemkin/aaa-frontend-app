from fastapi import Depends
from fastapi import FastAPI
from fastapi import Request
from fastapi import Response
from fastapi import UploadFile
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates

from lib.images import PolygonDrawer
from lib.images import image_to_img_src
from lib.images import open_image
from lib.models import Reader
from lib.models import get_model

app = FastAPI()
app.mount("/static", StaticFiles(directory="static"))
templates = Jinja2Templates(directory="templates")

DEFAULT_IMAGE_URL = (
    "https://images.unsplash.com/photo-1516321318423-f06f85e504b3"
    "?auto=format&fit=crop&w=1200&q=80"
)

PLACEHOLDER_ROWS = [
    {
        "name": "report_january.pdf",
        "date": "15.01.2026",
        "status": "Принят",
    },
    {
        "name": "budget_q1.xlsx",
        "date": "20.02.2026",
        "status": "Проверка",
    },
    {
        "name": "presentation.docx",
        "date": "10.03.2026",
        "status": "Отклонён",
    },
]


@app.get("/", response_class=HTMLResponse)
def get_index(request: Request) -> Response:
    return templates.TemplateResponse(
        request,
        "index.html",
        {
            "error": None,
            "image": DEFAULT_IMAGE_URL,
            "placeholder_rows": PLACEHOLDER_ROWS,
            "words": [],
        },
    )


@app.post("/", response_class=HTMLResponse)
def infer_model(
    file: UploadFile,
    request: Request,
    model: Reader = Depends(get_model, use_cache=True),
) -> Response:
    ctx: dict = {
        "image": DEFAULT_IMAGE_URL,
        "placeholder_rows": [],
        "words": [],
        "error": None,
    }
    try:
        image = open_image(file.file)
        draw = PolygonDrawer.from_image(image)
        words = []
        for coords, word, accuracy in model.readtext(image):
            draw.highlight_word(coords, word)
            cropped_word_image = draw.crop(coords)
            words.append(
                {
                    "image": image_to_img_src(cropped_word_image),
                    "word": word,
                    "accuracy": accuracy,
                }
            )
        highlighted_image = draw.get_highlighted_image()
        ctx.update(
            image=image_to_img_src(highlighted_image),
            words=words,
        )
    except Exception as err:
        ctx.update(error=str(err))
    return templates.TemplateResponse(request, "index.html", ctx)
