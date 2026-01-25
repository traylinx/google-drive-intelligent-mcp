import subprocess
import os
import sys
import logging

logger = logging.getLogger(__name__)

class ScriptExecutor:
    def __init__(self, venv_path: str, skills_dir: str):
        self.python_exe = os.path.join(venv_path, "bin", "python")
        self.skills_dir = skills_dir

    def run_skill(self, skill_name: str, args: list = None) -> str:
        """
        Runs a skill's main script.
        Assumes the skill is in a folder: skills_dir/skill_name/script.py
        """
        script_path = os.path.join(self.skills_dir, skill_name, "script.py")
        
        if not os.path.exists(script_path):
            return f"Error: Skill script not found at {script_path}"

        cmd = [self.python_exe, script_path]
        if args:
            cmd.extend(args)

        try:
            # Add the current src directory to PYTHONPATH so scripts can import DriveClient
            env = os.environ.copy()
            project_root = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
            mcp_root = os.path.join(project_root, "mcp", "google_drive")
            
            # Ensure the skills can find the modules in src (Cross-platform compatible)
            current_pythonpath = env.get("PYTHONPATH", "")
            if current_pythonpath:
                env["PYTHONPATH"] = f"{mcp_root}{os.pathsep}{current_pythonpath}"
            else:
                env["PYTHONPATH"] = mcp_root

            result = subprocess.run(
                cmd,
                capture_output=True,
                text=True,
                check=False,
                env=env,
                cwd=mcp_root
            )
            
            output = result.stdout
            if result.stderr:
                output += f"\n--- Errors/Warnings ---\n{result.stderr}"
            
            return output if output.strip() else "Script executed successfully with no output."

        except Exception as e:
            return f"Failed to execute skill: {str(e)}"
