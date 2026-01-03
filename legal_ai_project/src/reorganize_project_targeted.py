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

def identify_project_files():
    """Identify the actual project files that need to be moved."""
    
    # Define the known project files and directories
    project_files = []
    project_dirs = ["CPC", "CrPC", "PPC", "Family"]
    
    # Add known files
    for dir_name in project_dirs:
        if os.path.exists(dir_name):
            for file in os.listdir(dir_name):
                if file.endswith('.pdf'):
                    project_files.append((os.path.join(dir_name, file), 'raw'))
    
    # Check for PDFs in root directory
    for file in os.listdir("."):
        if file.endswith('.pdf') and os.path.isfile(file):
            project_files.append((file, 'raw'))
    
    # Check for specific project files
    if os.path.exists("text-preprocessing-task"):
        # Look for legal_dataset.csv
        csv_path = os.path.join("text-preprocessing-task", "text-preprocessing-task", "legal_dataset.csv")
        if os.path.exists(csv_path):
            project_files.append((csv_path, 'processed'))
        
        # Look for vectorized_data directory
        vector_data_path = os.path.join("text-preprocessing-task", "text-preprocessing-task", "vectorized_data")
        if os.path.exists(vector_data_path):
            project_files.append((vector_data_path, 'vectorized'))
    
    # Look for notebook files
    for file in os.listdir("."):
        if file.endswith('.ipynb') and os.path.isfile(file):
            project_files.append((file, 'notebooks'))
    
    # Look for pickle files
    for file in os.listdir("."):
        if file.endswith('.pkl') and os.path.isfile(file):
            project_files.append((file, 'models'))
    
    # Look for proposal files
    for file in os.listdir("."):
        if 'proposal' in file.lower() and file.endswith('.pdf'):
            project_files.append((file, 'docs'))
    
    return project_files

def move_project_files(project_root, project_files):
    """Move the identified project files to appropriate directories."""
    
    moved_items = []
    
    for src_path, category in project_files:
        if not os.path.exists(src_path):
            print(f"Source does not exist: {src_path}")
            continue
        
        if category == 'raw':
            target_dir = os.path.join(project_root, "data", "raw")
        elif category == 'processed':
            target_dir = os.path.join(project_root, "data", "processed")
        elif category == 'vectorized':
            target_dir = os.path.join(project_root, "data", "processed", "vectorized_data")
        elif category == 'notebooks':
            target_dir = os.path.join(project_root, "notebooks")
        elif category == 'models':
            target_dir = os.path.join(project_root, "models")
        elif category == 'demo':
            target_dir = os.path.join(project_root, "demo")
        elif category == 'docs':
            target_dir = os.path.join(project_root, "docs")
        else:
            print(f"Unknown category: {category} for {src_path}")
            continue
        
        # Create the target filename
        if os.path.isfile(src_path):
            file_name = os.path.basename(src_path)
            target_path = os.path.join(target_dir, file_name)
            
            # Handle duplicate filenames
            counter = 1
            original_target_path = target_path
            while os.path.exists(target_path):
                name, ext = os.path.splitext(original_target_path)
                target_path = f"{name}_{counter}{ext}"
                counter += 1
            
            try:
                shutil.move(src_path, target_path)
                print(f"Moved file: {src_path} -> {target_path}")
                moved_items.append((src_path, target_path))
            except Exception as e:
                print(f"Error moving file {src_path}: {e}")
        
        elif os.path.isdir(src_path):
            dir_name = os.path.basename(src_path)
            target_path = os.path.join(target_dir, dir_name)
            
            # Handle duplicate directory names
            counter = 1
            original_target_path = target_path
            while os.path.exists(target_path):
                target_path = f"{original_target_path}_{counter}"
                counter += 1
            
            try:
                shutil.move(src_path, target_path)
                print(f"Moved directory: {src_path} -> {target_path}")
                moved_items.append((src_path, target_path))
            except Exception as e:
                print(f"Error moving directory {src_path}: {e}")
    
    return moved_items

def move_remaining_directories(project_root):
    """Move any remaining legal document directories."""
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
    # Only remove directories that are empty and not the project root
    current_items = os.listdir(".")
    
    for item in current_items:
        item_path = os.path.join(".", item)
        if os.path.isdir(item_path):
            try:
                # Check if directory is empty
                if not os.listdir(item_path):
                    os.rmdir(item_path)
                    print(f"Removed empty directory: {item_path}")
            except Exception as e:
                print(f"Could not remove directory {item_path}: {e}")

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
        for file in files[:10]:  # Limit to first 10 files to keep output readable
            print(f"{subindent}{file}")
        if len(files) > 10:
            print(f"{subindent}... and {len(files) - 10} more files")

def main():
    """Main function to orchestrate the reorganization."""
    print("Starting project reorganization...")
    
    # Create project structure
    project_root = create_project_structure()
    
    # Identify project files
    project_files = identify_project_files()
    print(f"\nFound {len(project_files)} project items to move")
    
    # Move project files
    moved_items = move_project_files(project_root, project_files)
    
    # Move any remaining legal document directories
    move_remaining_directories(project_root)
    
    # Remove empty directories
    remove_empty_dirs()
    
    # Print final structure
    print_final_structure(project_root)
    
    print(f"\nMoved {len(moved_items)} items successfully!")
    print("Project reorganization completed!")

if __name__ == "__main__":
    main()