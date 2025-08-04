#!/usr/bin/env python3
import json
import os
from pathlib import Path

def get_claude_config_path():
    """Get the path to ~/.claude.json"""
    return Path.home() / ".claude.json"

def load_projects():
    """Load project list from ~/.claude.json"""
    config_path = get_claude_config_path()
    
    if not config_path.exists():
        print(f"Claude config file not found at {config_path}")
        return {}
    
    try:
        with open(config_path, 'r', encoding='utf-8') as f:
            config = json.load(f)
        
        projects = config.get('projects', {})
        return projects
    
    except json.JSONDecodeError as e:
        print(f"Error parsing JSON: {e}")
        return {}
    except Exception as e:
        print(f"Error reading config file: {e}")
        return {}

def get_file_size(file_path):
    """Get file size in human-readable format"""
    try:
        size = os.path.getsize(file_path)
        for unit in ['B', 'KB', 'MB', 'GB']:
            if size < 1024.0:
                return f"{size:.1f}{unit}"
            size /= 1024.0
        return f"{size:.1f}TB"
    except OSError:
        return "N/A"

def get_project_data_size(project_data):
    """Estimate project data size by JSON string length"""
    try:
        project_json = json.dumps(project_data, ensure_ascii=False)
        size = len(project_json.encode('utf-8'))
        for unit in ['B', 'KB', 'MB', 'GB']:
            if size < 1024.0:
                return f"{size:.1f}{unit}"
            size /= 1024.0
        return f"{size:.1f}TB"
    except:
        return "N/A"

def list_projects():
    """List all projects with their paths and data sizes"""
    config_path = get_claude_config_path()
    
    # Show total config file size
    total_size = get_file_size(config_path)
    print(f"Total ~/.claude.json size: {total_size}")
    print()
    
    projects = load_projects()
    
    if not projects:
        print("No projects found.")
        return
    
    print("Claude Projects:")
    print("-" * 80)
    print(f"{'#':<3} {'Project Path':<50} {'Data Size':<10}")
    print("-" * 80)
    
    for i, (project_path, project_data) in enumerate(projects.items(), 1):
        data_size = get_project_data_size(project_data)
        print(f"{i:<3} {project_path:<50} {data_size:<10}")

def remove_project(project_path):
    """Remove a specific project from ~/.claude.json"""
    config_path = get_claude_config_path()
    backup_path = config_path.with_suffix('.json.backup')
    
    if not config_path.exists():
        print(f"Claude config file not found at {config_path}")
        return False
    
    try:
        # Create backup first
        import shutil
        shutil.copy2(config_path, backup_path)
        print(f"Backup created: {backup_path}")
        
        # Load current config
        with open(config_path, 'r', encoding='utf-8') as f:
            config = json.load(f)
        
        # Check if project exists
        if 'projects' not in config or project_path not in config['projects']:
            print(f"Project '{project_path}' not found in config.")
            return False
        
        # Remove the project
        del config['projects'][project_path]
        
        # Write to temporary file first
        temp_path = config_path.with_suffix('.json.tmp')
        with open(temp_path, 'w', encoding='utf-8') as f:
            json.dump(config, f, indent=2, ensure_ascii=False)
        
        # Replace original file
        temp_path.replace(config_path)
        
        print(f"Successfully removed project: {project_path}")
        print("Please restart Claude Code to see changes.")
        return True
    
    except PermissionError:
        print("Permission denied. Please close Claude Code and try again.")
        return False
    except json.JSONDecodeError as e:
        print(f"Error parsing JSON: {e}")
        return False
    except Exception as e:
        print(f"Error modifying config file: {e}")
        print(f"Backup available at: {backup_path}")
        return False

def remove_project_interactive():
    """Interactive project removal"""
    projects = load_projects()
    
    if not projects:
        print("No projects found.")
        return
    
    # Display projects with numbers
    print("Select a project to remove:")
    print("-" * 50)
    project_list = list(projects.keys())
    
    for i, project_path in enumerate(project_list, 1):
        print(f"{i}. {project_path}")
    
    try:
        choice = input("\nEnter project number (or 'q' to quit): ").strip()
        
        if choice.lower() == 'q':
            print("Cancelled.")
            return
        
        project_index = int(choice) - 1
        
        if 0 <= project_index < len(project_list):
            selected_project = project_list[project_index]
            
            # Confirm removal
            confirm = input(f"Remove '{selected_project}'? (y/N): ").strip().lower()
            
            if confirm == 'y':
                remove_project(selected_project)
            else:
                print("Cancelled.")
        else:
            print("Invalid selection.")
    
    except ValueError:
        print("Invalid input. Please enter a number.")
    except KeyboardInterrupt:
        print("\nCancelled.")

if __name__ == "__main__":
    import sys
    
    if len(sys.argv) == 1:
        # No arguments - show interactive menu
        print("Claude Project Manager")
        print("=" * 50)
        
        while True:
            print("\nOptions:")
            print("1. List projects")
            print("2. Remove project")
            print("3. Quit")
            
            choice = input("\nSelect option (1-3): ").strip()
            
            if choice == '1':
                list_projects()
            elif choice == '2':
                remove_project_interactive()
            elif choice == '3':
                break
            else:
                print("Invalid option.")
    
    elif len(sys.argv) == 2:
        command = sys.argv[1]
        
        if command == "list":
            list_projects()
        elif command == "remove":
            remove_project_interactive()
        else:
            print(f"Unknown command: {command}")
            print("Usage: python claude_project_manager.py [list|remove]")
    
    elif len(sys.argv) == 3:
        command = sys.argv[1]
        project_path = sys.argv[2]
        
        if command == "remove":
            remove_project(project_path)
        else:
            print(f"Unknown command: {command}")
            print("Usage: python claude_project_manager.py remove <project_path>")
    
    else:
        print("Usage:")
        print("  python claude_project_manager.py                    # Interactive mode")
        print("  python claude_project_manager.py list               # List projects")
        print("  python claude_project_manager.py remove             # Interactive removal")
        print("  python claude_project_manager.py remove <path>      # Remove specific project")