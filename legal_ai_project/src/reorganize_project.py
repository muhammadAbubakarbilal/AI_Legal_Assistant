import os
import shutil
from pathlib import Path

def create_project_structure():
    """Create the legal AI project structure."""
    project_root = "legal_ai_project"
    
    # Define the directory structure
    directories = [
        os.path.join(project_root, "data", "raw"),
        os.path.join(project_root, "data", "processed"),
        os.path.join(project_root, "data", "processed", "vectorized_data"),
        os.path.join(project_root, "notebooks"),
        os.path.join(project_root, "src"),
        os.path.join(project_root, "models"),
        os.path.join(project_root, "demo"),
        os.path.join(project_root, "docs")
    ]
    
    # Create directories
    for directory in directories:
        os.makedirs(directory, exist_ok=True)
        print(f"Created directory: {directory}")
    
    return project_root

def move_files_to_structure(project_root):
    """Move files to the appropriate directories."""
    
    # Define file patterns and their target directories
    file_moves = {
        # PDF files (legal documents) -> data/raw/
        "*.pdf": os.path.join(project_root, "data", "raw"),
        
        # CSV files -> data/processed/
        "*.csv": os.path.join(project_root, "data", "processed"),
        
        # Jupyter notebooks -> notebooks/
        "*.ipynb": os.path.join(project_root, "notebooks"),
        
        # Pickle files -> models/
        "*.pkl": os.path.join(project_root, "models"),
        
        # Demo files -> demo/
        "*demo*": os.path.join(project_root, "demo"),
        "*Demo*": os.path.join(project_root, "demo"),
        
        # Documentation files -> docs/
        "*proposal*": os.path.join(project_root, "docs"),
        "*Proposal*": os.path.join(project_root, "docs"),
        "*.md": os.path.join(project_root, "docs"),
    }
    
    # Get all files in current directory and subdirectories (excluding legal_ai_project)
    current_dir = Path(".")
    all_files = []
    
    for ext in ["*.pdf", "*.csv", "*.ipynb", "*.pkl", "*.md"]:
        all_files.extend(list(current_dir.rglob(ext)))
    
    # Also add specific files that might not match extensions
    all_files.extend(list(current_dir.rglob("*proposal*")))
    all_files.extend(list(current_dir.rglob("*Proposal*")))
    all_files.extend(list(current_dir.rglob("*demo*")))
    all_files.extend(list(current_dir.rglob("*Demo*")))
    
    # Remove files that are already in legal_ai_project
    all_files = [f for f in all_files if "legal_ai_project" not in str(f)]
    
    moved_files = set()  # Track moved files to avoid duplicates
    
    for file_path in all_files:
        if file_path in moved_files:
            continue
            
        file_name = file_path.name
        src_path = str(file_path)
        
        # Determine target directory based on file extension
        target_dir = None
        
        if file_name.endswith('.pdf'):
            target_dir = os.path.join(project_root, "data", "raw")
        elif file_name.endswith('.csv'):
            target_dir = os.path.join(project_root, "data", "processed")
        elif file_name.endswith('.ipynb'):
            target_dir = os.path.join(project_root, "notebooks")
        elif file_name.endswith('.pkl'):
            target_dir = os.path.join(project_root, "models")
        elif 'proposal' in file_name.lower() or 'Proposal' in file_name:
            target_dir = os.path.join(project_root, "docs")
        elif 'demo' in file_name.lower() or 'Demo' in file_name:
            target_dir = os.path.join(project_root, "demo")
        elif file_name.endswith('.md'):
            target_dir = os.path.join(project_root, "docs")
        
        if target_dir and os.path.exists(src_path):
            target_path = os.path.join(target_dir, file_name)
            
            # Handle duplicate filenames by adding a number
            counter = 1
            original_target_path = target_path
            while os.path.exists(target_path):
                name, ext = os.path.splitext(original_target_path)
                target_path = f"{name}_{counter}{ext}"
                counter += 1
            
            try:
                shutil.move(src_path, target_path)
                print(f"Moved: {src_path} -> {target_path}")
                moved_files.add(file_path)
            except Exception as e:
                print(f"Error moving {src_path}: {e}")

def move_subdirectories(project_root):
    """Move legal document directories to data/raw."""
    legal_dirs = ["CPC", "CrPC", "PPC", "Family", "Cyber"]
    
    for dir_name in legal_dirs:
        src_path = os.path.join(".", dir_name)
        if os.path.exists(src_path):
            target_path = os.path.join(project_root, "data", "raw", dir_name)
            
            # Handle duplicate directory names
            counter = 1
            original_target_path = target_path
            while os.path.exists(target_path):
                target_path = f"{original_target_path}_{counter}"
                counter += 1
            
            try:
                shutil.move(src_path, target_path)
                print(f"Moved directory: {src_path} -> {target_path}")
            except Exception as e:
                print(f"Error moving directory {src_path}: {e}")

def remove_empty_dirs():
    """Remove empty directories after moving files."""
    current_dir = Path(".")
    
    for dir_path in current_dir.rglob("*"):
        if dir_path.is_dir() and not any(dir_path.iterdir()) and "legal_ai_project" not in str(dir_path):
            try:
                dir_path.rmdir()
                print(f"Removed empty directory: {dir_path}")
            except Exception as e:
                print(f"Could not remove directory {dir_path}: {e}")

def print_final_structure(project_root):
    """Print the final project structure."""
    print("\n" + "="*50)
    print("FINAL PROJECT STRUCTURE:")
    print("="*50)
    
    for root, dirs, files in os.walk(project_root):
        level = root.replace(project_root, '').count(os.sep)
        indent = ' ' * 2 * level
        print(f"{indent}{os.path.basename(root)}/")
        subindent = ' ' * 2 * (level + 1)
        for file in files:
            print(f"{subindent}{file}")

def main():
    """Main function to orchestrate the reorganization."""
    print("Starting project reorganization...")
    
    # Create project structure
    project_root = create_project_structure()
    
    # Move files to appropriate directories
    move_files_to_structure(project_root)
    
    # Move legal document directories
    move_subdirectories(project_root)
    
    # Remove empty directories
    remove_empty_dirs()
    
    # Print final structure
    print_final_structure(project_root)
    
    print("\nProject reorganization completed successfully!")

if __name__ == "__main__":
    main()