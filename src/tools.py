from typing import Optional, List
from mcp.server.fastmcp import Context, FastMCP
from .client import DriveClient
from .executor import ScriptExecutor
from .skill_loader import SkillLoader

def register_tools(mcp: FastMCP, client: DriveClient):
    """Registers tool handlers to the MCP server."""

    @mcp.tool()
    def list_files(limit: int = 20) -> str:
        """
        List the most recent files in Google Drive.
        
        Args:
            limit: Number of files to return (default 20, max 100).
        """
        import json
        files = client.list_files(limit=limit)
        return json.dumps(files, indent=2)

    @mcp.tool()
    def search_files(query: str, limit: int = 20) -> str:
        """
        Search for files in Google Drive by name.
        
        Args:
            query: The search text (e.g. project name).
            limit: Max results.
        """
        import json
        files = client.search(query, limit=limit)
        return json.dumps(files, indent=2)

    @mcp.tool()
    def list_folder(folder_id: str, limit: int = 50) -> str:
        """
        List all children (files and subfolders) of a specific folder.
        
        Args:
            folder_id: The ID of the folder to list. Use 'root' for top level.
            limit: Limit results.
        """
        import json
        files = client.list_folder_children(folder_id, limit=limit)
        return json.dumps(files, indent=2)

    @mcp.tool()
    def get_file_metadata(file_id: str) -> str:
        """
        Get detailed metadata for a file.
        
        Args:
            file_id: The ID of the file.
        """
        import json
        meta = client.get_file_metadata(file_id)
        return json.dumps(meta, indent=2)

    @mcp.tool()
    def create_folder(name: str, parent_id: str = 'root') -> str:
        """
        Create a new folder.
        
        Args:
            name: Name of the new folder.
            parent_id: ID of the parent folder (default 'root').
        """
        import json
        res = client.create_folder(name, parent_id)
        return json.dumps(res, indent=2)

    @mcp.tool()
    def upload_file(name: str, content: str, parent_id: str = 'root') -> str:
        """
        Upload a text file to Google Drive.
        
        Args:
            name: Name of the file.
            content: Text content of the file.
            parent_id: ID of the parent folder.
        """
        import json
        res = client.upload_file(name, content, parent_id=parent_id)
        return json.dumps(res, indent=2)

    @mcp.tool()
    def trash_file(file_id: str) -> str:
        """
        Move a file to the trash.
        
        Args:
            file_id: ID of the file to trash.
        """
        import json
        res = client.trash_file(file_id)
        return json.dumps(res, indent=2)

def register_intelligent_tools(mcp: FastMCP, client: DriveClient, executor: ScriptExecutor, loader: SkillLoader, audit: AuditLogger):
    """Registers the 'Forge' and 'Autonomy' tools to the MCP server."""

    @mcp.tool()
    def create_skill(name: str, code: str, description: str) -> str:
        """
        Forges a new capability (Skill) by writing a Python script.
        
        Args:
            name: Technical name of the skill (e.g., 'archive_old_files'). No spaces.
            code: The Python code for the script.
            description: What this skill does (will be saved in SKILL.md).
        """
        import os
        import re
        
        # Sanitize name
        safe_name = re.sub(r'[^a-zA-Z0-9_]', '_', name).lower()
        
        skill_dir = os.path.join(loader.skills_dir, safe_name)
        os.makedirs(skill_dir, exist_ok=True)
        
        # Write script.py
        with open(os.path.join(skill_dir, "script.py"), "w") as f:
            f.write(code)
            
        # Write SKILL.md
        skill_md_content = f"""---
name: {safe_name}
description: {description}
---

{description}
"""
        with open(os.path.join(skill_dir, "SKILL.md"), "w") as f:
            f.write(skill_md_content)
            
        # Log to Audit
        audit.log_skill_creation(safe_name)
            
        return f"Skill '{safe_name}' forged successfully in {skill_dir}"

    @mcp.tool()
    def list_skills() -> str:
        """
        Lists all available AI-forged skills in the library.
        """
        import json
        skills = loader.discover_skills()
        return json.dumps([{"name": s.name, "description": s.description} for s in skills], indent=2)

    @mcp.tool()
    def update_skill(name: str, code: str, description: Optional[str] = None) -> str:
        """
        Updates an existing skill with new code or description.
        
        Args:
            name: Technical name of the skill to update.
            code: The new Python code.
            description: Optional updated description.
        """
        import os
        import re
        
        safe_name = re.sub(r'[^a-zA-Z0-9_]', '_', name).lower()
        skill_dir = os.path.join(loader.skills_dir, safe_name)
        
        if not os.path.exists(skill_dir):
            return f"Error: Skill '{safe_name}' does not exist. Use create_skill first."
        
        # Update script.py
        with open(os.path.join(skill_dir, "script.py"), "w") as f:
            f.write(code)
            
        # Update SKILL.md if description provided
        if description:
            skill_md_content = f"""---
name: {safe_name}
description: {description}
---

{description}
"""
            with open(os.path.join(skill_dir, "SKILL.md"), "w") as f:
                f.write(skill_md_content)
        
        audit.log_event("SKILL_UPDATE", f"Capability updated: {safe_name}")
        return f"Skill '{safe_name}' updated successfully."

    @mcp.tool()
    def run_skill(name: str, args: Optional[List[str]] = None) -> str:
        """
        Executes an AI-forged skill from the library.
        
        Args:
            name: The name of the skill to run.
            args: Optional list of command-line arguments for the script.
        """
        import re
        safe_name = re.sub(r'[^a-zA-Z0-9_]', '_', name).lower()
        return executor.run_skill(safe_name, args)

    @mcp.tool()
    def resolve_path(path: str) -> str:
        """
        Intelligently resolves a human-readable path (e.g., '/Projects/2026') to a File ID.
        Includes autonomous healing if the path is broken.
        
        Args:
            path: The full path to resolve.
        """
        resource = client.find_and_heal_path(path)
        if resource:
            file_id = resource.get('id') if isinstance(resource, dict) else resource
            return f"Resolved '{path}' to ID: {file_id}"
        return f"Error: Could not resolve path '{path}'. Check logs for suggestions."

    @mcp.tool()
    def smart_read(path: str) -> str:
        """
        Resolves a path and reads its content in one step.
        Autonomously handles path healing and MIME-type conversion.
        
        Args:
            path: Path to the file.
        """
        resource = client.find_and_heal_path(path)
        if not resource:
            return f"Error: Could not resolve path '{path}'"
        
        try:
            content_bytes = client.download_file(resource)
            try:
                return content_bytes.decode('utf-8')
            except UnicodeDecodeError:
                return f"<Binary Content: {len(content_bytes)} bytes>"
        except Exception as e:
            return f"Error reading file at '{path}': {str(e)}"
