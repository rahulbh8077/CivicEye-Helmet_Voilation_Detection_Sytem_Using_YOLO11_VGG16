Store separately licensed YOLO datasets here. Record each source, license, attribution and any restrictions on redistribution or use. Keep images and labels in matching train, val and test directories. Preserve a held-out camera or scene split for evaluation.

## Kaggle Bikes Helmets dataset

The [Helmet Detection dataset](https://www.kaggle.com/datasets/andrewmvd/helmet-detection/data) is published as CC0 and credits Make ML's Bikes Helmets Dataset. Keep the original archive at `datasets/kaggle-helmet.zip`. This command creates a new YOLO dataset from the PASCAL VOC annotations.

```powershell
.\.venv\Scripts\python.exe -m training.prepare_kaggle_helmet datasets/kaggle-helmet.zip datasets/helmet_dataset
.\.venv\Scripts\python.exe -m training.train_helmet --weights weights/yolo11n.pt --device cpu --epochs 8 --batch 12 --imgsz 256 --patience 4 --lr .001 --name kaggle-helmet-cpu
```

The converter remaps `With Helmet` to `helmet` and `Without Helmet` to `no_helmet`. It generates contextual head crops and assigns each original image to a single split before cropping. Exact duplicate image files are collapsed. The held-out split measures performance on crops from this dataset. A separate traffic video is needed to evaluate rider association and violation tracking together.

