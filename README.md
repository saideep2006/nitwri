# AI VisionGuard

AI VisionGuard is a local, single-user workspace for object detection and controlled digital robustness experiments. It runs a pretrained Torchvision Faster R-CNN detector, draws predictions over uploaded images, applies selected image transformations, and compares predictions with a documented IoU matching policy. No account, database, or external analysis service is used.

## Problem and objectives

Object detectors can respond differently when image brightness, blur, noise, orientation, or scale changes. VisionGuard provides a reproducible local workflow to inspect predictions under these shifts. It aims to:

- Run COCO-pretrained Faster R-CNN inference on one or many JPG/PNG images.
- Visualize labels, confidence scores, and boxes.
- Compare original and transformed detections using class-aware IoU matching.
- Summarize the observed consistency in charts and a PDF report.
- Keep local history small by storing only run summaries in browser storage.

## Features

- Responsive dashboard with empty states until real analyses exist.
- Single image and batch upload, previews, removal, type and size checks.
- Configurable confidence filtering and six controlled digital transformations.
- CPU inference by default, with CUDA selected automatically when available.
- Detection and transformation comparison for each uploaded image.
- Analytics from actual backend predictions, local run history, and ReportLab PDF export.
- No authentication, user profiles, or database.

## Architecture

```text
React + Vite browser app
  ├─ Axios multipart requests ──> FastAPI
  ├─ localStorage: small analysis summaries only
  └─ Recharts: charts from the current result payload

FastAPI
  ├─ Image validation (Pillow) ──> Faster R-CNN (Torchvision / COCO)
  ├─ Transformations (OpenCV / NumPy)
  ├─ IoU matching and metrics
  └─ In-memory analysis registry ──> ReportLab PDF
```

## Technology stack

- Frontend: React 18, Vite, JavaScript, Tailwind CSS, Axios, React Router, Recharts, Lucide.
- Backend: Python, FastAPI, Uvicorn, PyTorch, Torchvision, OpenCV, Pillow, NumPy, ReportLab.
- Tests: pytest, FastAPI TestClient, HTTPX.

## Folder structure

```text
AI-VisionGuard/
├── frontend/                 # React and Vite app
│   └── src/
│       ├── services/api.js   # FastAPI client
│       ├── App.jsx           # Pages, upload workflow, charts
│       └── index.css         # Dashboard styling
├── backend/
│   ├── app/
│   │   ├── main.py           # FastAPI app and CORS
│   │   ├── models/           # Lazy Torchvision detector
│   │   ├── routes/           # Detect, transform, analyze, reports
│   │   ├── services/         # Detection, image and report logic
│   │   ├── schemas/          # Shared response schemas
│   │   └── utils/            # Upload validation and image encoding
│   ├── tests/
│   ├── reports/              # Generated PDF output (ignored by git)
│   └── requirements.txt
└── README.md
```

## Requirements

- Windows 10/11, Python 3.11–3.14, and Node.js 20 or newer.
- 4 GB+ memory recommended; inference is slower on CPU.
- Internet access on first model use so Torchvision can download COCO weights. Subsequent starts reuse Torch's model cache.
- For CUDA, install the PyTorch/Torchvision builds matching your CUDA runtime using the official PyTorch selector. CPU is supported without CUDA.

## Backend setup (Windows PowerShell)

From the project root:

```powershell
cd .\backend
py -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
python -m uvicorn app.main:app --host 127.0.0.1 --port 8000 --reload
```

The API is at `http://127.0.0.1:8000`; interactive docs are at `http://127.0.0.1:8000/docs`. The model loads lazily the first time an image is analyzed. This keeps health checks and the initial server startup fast. The first inference downloads the selected pretrained weights if they are not cached.

## Frontend setup (Windows PowerShell)

In a second terminal, from the project root:

```powershell
cd .\frontend
Copy-Item .env.example .env
npm install
npm run dev
```

Open the local URL printed by Vite (normally `http://127.0.0.1:5173`; Vite may use `5174` if `5173` is occupied). Set `VITE_API_BASE_URL` in `frontend/.env` if the backend uses a different URL. The API permits local development origins on ports `5173` and `5174` for `localhost` and `127.0.0.1`.

## Production deployment

The root `Dockerfile` builds the Vite frontend and serves it from FastAPI, so the deployed frontend and API share one origin. The included `render.yaml` is configured for Render's Singapore region and a 2 GB web-service plan. Render's free 512 MB service is not suitable for running this Torchvision model.

To deploy on Render:

1. Create a GitHub repository for this project and push the project files, including `Dockerfile` and `render.yaml`.
2. In Render, create a **Blueprint** from that repository and review the service plan before deploying.
3. After deployment, open the generated service URL. The React app is served at `/`, and the API health endpoint is `/api/health`.

The Docker image uses CPU PyTorch wheels. The first image analysis downloads pretrained COCO weights, so the first run can take longer than later runs. Analysis results are held in memory and disappear when the service restarts. This application has no authentication; a public deployment allows anyone with the URL to submit images and use detector CPU time.

Build and run the same container locally with Docker:

```powershell
docker build -t visionguard .
docker run --rm -p 8000:8000 visionguard
```

Open `http://127.0.0.1:8000`. To host the frontend separately, set `VITE_API_BASE_URL` during its build and set the backend's `FRONTEND_ORIGINS` environment variable to the frontend's exact origin.

## Model and inference

The detector uses `fasterrcnn_resnet50_fpn_v2` with `FasterRCNN_ResNet50_FPN_V2_Weights.DEFAULT` and the weight metadata's COCO category labels. The model is initialized once on demand and placed on CUDA when `torch.cuda.is_available()`; otherwise it runs on CPU. RGB input images are converted to Torchvision tensors. The default minimum model score is 0.75 and can be set from 0.01 to 0.99. This is a filtering threshold, not a correctness guarantee; a higher value can suppress weak false positives while also hiding real objects. The backend does not synthesize or mock detections. If Torch/Torchvision installation, model download, or inference fails, the API returns HTTP 503 with the reason.

## API

All routes use `/api`.

| Method and path | Purpose | Inputs / response |
| --- | --- | --- |
| `GET /api/health` | Health and detector state | JSON; does not initialize model weights |
| `POST /api/detect` | Basic detection | Multipart `images` (repeatable), `confidence_threshold` |
| `POST /api/transform` | Return transformed previews | Multipart `images`, `transformations` JSON array |
| `POST /api/analyze` | Detection and optional robustness evaluation | Multipart `images`, `analysis_mode` (`basic` or `robustness`), `confidence_threshold`, `transformations` JSON array |
| `GET /api/reports/{analysis_id}` | Generate a PDF for an active analysis | `application/pdf`; 404 after backend restart or unknown ID |

Transformation specs look like:

```json
[{"type":"brightness","parameters":{"brightness":18}},{"type":"blur","parameters":{"blur":5}}]
```

Supported transforms: brightness (−100…100), contrast (0.4…2.5), blur kernel (1…15), rotation (−45…45 degrees), Gaussian noise sigma (0…40), and resize factor (0.5…1.5). Repeated submissions of an identical image/noise configuration use deterministic Gaussian noise.

Limits: 12 MB per image, 30 megapixels per image, 12 images per batch, JPG/JPEG/PNG only. The service accepts only images verified and decoded by Pillow. Reports and active analyses are held in memory for this local project; restarting the backend clears report availability. The upload/report folders are reserved for local use; image uploads are processed from memory and are not retained.

## Robustness metric definitions

- **IoU (Intersection over Union):** area of the intersection of two boxes divided by the area of their union.
- **Matching:** candidate pairs must have the same predicted class and IoU ≥ 0.50. Candidates are sorted by descending IoU and greedily paired one-to-one; each original and transformed box can be matched once.
- **Matched detections:** number of accepted pairs.
- **Lost detections:** original count − matched count.
- **New detections:** transformed count − matched count.
- **Detection consistency (%):** matched detections / original detections × 100. If the original count is zero, consistency is 100% when transformed count is also zero, otherwise 0%.
- **Confidence change:** mean (transformed confidence − original confidence) across matched pairs, expressed in percentage points. When no pairs exist it is 0.
- **Robustness score:** equals detection consistency for the chosen transformation and threshold.

These are prediction consistency measures, not detection accuracy. Confidence is not calibrated ground-truth correctness. No annotations are supplied or evaluated. Score behavior depends on the model, threshold, transformation parameters, image size, matching threshold, and greedy matching policy. Rotation, resizing, and geometric changes can also move box coordinates. This does not establish physical-world robustness or adversarial resistance.

## ShapeShifter research acknowledgement

The project was reviewed at [shangtse/robust-physical-attack](https://github.com/shangtse/robust-physical-attack). The repository describes the ECML-PKDD 2018 ShapeShifter physical attack and is under the BSD 3-Clause license. Its README requires the TensorFlow Object Detection API, protobuf compilation, patched Lucid and Object Detection API dependencies, and describes a Python 3.6-era Pipenv environment. This project uses Torchvision and does not copy or adapt its attack code. `shapeshifter_adapter.py` reports it as unavailable; no ShapeShifter attack is claimed or included. To adapt the upstream source in future, preserve its BSD 3-Clause notice and conditions.

## Testing

Backend tests cover health, transformations, invalid parameters, IoU, matching and edge cases, and PDF generation:

```powershell
cd .\backend
.\.venv\Scripts\Activate.ps1
python -m pytest -q
```

Create an example multipart API request (after starting the backend):

```powershell
curl.exe -X POST http://127.0.0.1:8000/api/analyze `
  -F "images=@C:\path\to\photo.jpg" `
  -F "analysis_mode=robustness" `
  -F "confidence_threshold=0.75" `
  -F 'transformations=[{"type":"brightness","parameters":{"brightness":18}}]'
```

Build the frontend:

```powershell
cd .\frontend
npm test
npm run build
```

## Limitations

- COCO pretrained labels cover common categories; unseen objects may not receive useful labels.
- This application does not use ground-truth labels and cannot report model accuracy.
- Analysis result payloads, including previews, remain in browser memory; only compact summaries are written to localStorage. Refreshing loses full results.
- The in-memory backend report registry is cleared when the server restarts.
- The UI is intended for a local single-user development workspace. Do not expose the unauthenticated service publicly.
- ShapeShifter's legacy TensorFlow attack implementation is not integrated.

## Future enhancements

Potential next steps include optional ground-truth annotation import, exportable experiment settings, model/device selection, an explicit model warm-up status, and a separately validated modern adversarial-attack adapter.
