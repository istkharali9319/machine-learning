from fastapi import APIRouter,Request
from fastapi.responses import RedirectResponse
from app.core.templates import templates
import pandas as pd
import matplotlib.pyplot as plt
import os
import uuid

router = APIRouter(
    prefix="/admin/pandas",
    tags = ["Pandas"],
    include_in_schema=False
)
CSV_FILE_PATH="app/static/files/students.xlsx"

# This route reads an Excel file using pandas,
# processes the data into a structured format,
# and returns/displays it as a table in the response.

@router.get("/preview")
def preview_page(request:Request):
    df = pd.read_excel(CSV_FILE_PATH)
    df = df.fillna("-") # Replace NaN values with a placeholder (e.g., "-") for better display
    return templates.TemplateResponse("admin/pandas/preview.html",{
        "request":request,
        "data":df.to_dict(orient="records"),
        "shape":df.shape
    })

@router.get("/summary")
def summary_page(request:Request):
    df = pd.read_excel(CSV_FILE_PATH)
    df = df.describe().fillna("-") # Replace NaN values with a placeholder (e.g., "-") for better display
    df.index.name = "stat"  # name the index
    df = df.reset_index()   # move index into a column called "stat"

    return templates.TemplateResponse("admin/pandas/summary.html",{
        "request":request,
        "data":df.to_dict(orient="records"),
        "shape":df.shape,
        "columns":list(df.columns)
    })

@router.get("/missing")
def missing_page(request:Request):
    df = pd.read_excel(CSV_FILE_PATH)
    filename = f"plot_image.png"
    filepath = f"app/static/files/{filename}"
    file_url = f"/static/files/{filename}"
    counts = df.isnull().sum()
    counts = counts[counts > 0]

    plt.figure(figsize=(12, 8))
    bars = plt.bar(counts.index, counts.values)

    # ✅ Add values on top of bars
    for bar in bars:
        y = bar.get_height()
        plt.text(
            bar.get_x() + bar.get_width()/2,
            y,
            int(y),
            ha='center',
            va='bottom',
            fontsize=10
        )

    plt.ylim(0, 4)
    counts.plot(kind="bar")
   # 🔥 Force full range
    plt.ylim(0, 4)

    # 🔥 Force ticks
    plt.yticks([0, 1, 2, 3, 4])
    plt.xticks(rotation=45, ha='right')
    plt.title("Missing Values Count")
    plt.xlabel("Name of coulmn")
    plt.ylabel("Count of missing values")
    plt.savefig(filepath)
    plt.close()

    
    # missing_counts = missing_counts[missing_counts > 0]  # Filter only columns with missing values
    # print(missing_counts)
    return  templates.TemplateResponse("admin/pandas/missing.html",{
        "request":request,
        'null_counts': counts.to_dict(),
        "shape":df.shape,
        "filepath":file_url
    })