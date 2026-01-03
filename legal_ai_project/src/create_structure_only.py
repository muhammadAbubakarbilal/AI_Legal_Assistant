import os
import shutil
from pathlib import Path

def main():
    """Simple script to create project structure and move files appropriately."""
    
    print("Creating legal AI project structure...")
    
    # Create main project directory structure
    dirs_to_create = [
        "legal_ai_project/data/raw",
        "legal_ai_project/data/processed",
        "legal_ai_project/data/processed/vectorized_data",
        "legal_ai_project/notebooks",
        "legal_ai_project/src",
        "legal_ai_project/models",
        "legal_ai_project/demo",
        "legal_ai_project/docs"
    ]
    
    for dir_path in dirs_to_create:
        os.makedirs(dir_path, exist_ok=True)
        print(f"Created: {dir_path}")
    
    print("\nProject structure created successfully!")
    print("\nNote: The original project files are expected to be in the parent directory.")
    print("This includes:")
    print("- Legal document PDFs (CPC, CrPC, PPC, Family, Cyber directories)")
    print("- legal_dataset.csv")
    print("- Jupyter notebooks (Task1.ipynb, model_training.ipynb, etc.)")
    print("- Text preprocessing files")
    print("- Any pickle files (trained models, vectorizers)")
    
    print("\nThe reorganization would typically involve:")
    print("1. Moving PDF files to legal_ai_project/data/raw/")
    print("2. Moving CSV files to legal_ai_project/data/processed/")
    print("3. Moving notebook files to legal_ai_project/notebooks/")
    print("4. Moving Python files to legal_ai_project/src/")
    print("5. Moving pickle files to legal_ai_project/models/")
    print("6. Moving any proposal documents to legal_ai_project/docs/")
    
    print("\nProject structure created successfully!")

if __name__ == "__main__":
    main()