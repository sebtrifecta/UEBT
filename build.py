from pathlib import Path

import json
import subprocess

project_name = ""
project_module = ""
project_root = ""
uproject_path = ""
ue_path = ""

class_prefixes = {
    "A": "Actor",
    "U": "Object",
    "F": "Struct",
    "E": "Enum",
    "I": "Interface"
}

def load_config():
    global project_name,project_root,project_module,uproject_path,ue_path

    with open("ue_build_config.json", "r") as file:
        config = json.load(file)
        project_name = config["Project"]["Name"]
        project_root = config["Project"]["Root"]

        project_module = config["Module"]["Name"]

        if project_root == ".":
            project_root = Path.cwd()

        uproject_path = f"{project_root}/{project_name}.uproject"
        ue_path = config["Engine"]["Path"]

command_info = {
    "build_project": {
        "desc": "Build UE project"
    },
    "compile": {
        "desc": "Compile UE project"
    },
    "new": {
        "desc": "Create a new class of a certain type, using UE prefixes"
    }
}

def build_project():
    subprocess.run([
        f"{ue_path}/Engine/Binaries/DotNET/UnrealBuildTool.exe",
        "-projectfiles",
        f"-project={uproject_path}"
    ])

def build_cpp():
    subprocess.run([
        f"{ue_path}/Engine/Build/BatchFiles/Build.bat",
        f"{project_name}Editor",
        "Win64",
        "Development",
        f"{uproject_path}"
    ])

def get_inferred_class_info(raw_name: str):
    prefix = raw_name[0].upper()
    type = class_prefixes.get(prefix)

    if type and raw_name.endswith("Component"):
        return {
            "prefix": prefix,
            "type": "Component",
            "class_name": raw_name[1:]
        }
    
    return {
        "prefix": prefix,
        "type": type,
        "class_name": raw_name[1:]
    }
    
def generate_class(raw_name,type,module_name,file_output):
    info = get_inferred_class_info(raw_name)
    class_name = info["class_name"]

    if type == None:
        type = info["type"]

        if type == None:
            print("ERROR: Missing prefix for class")
            return

    header = None
    source = None

    header_path = Path(f"templates/class_{type.lower()}_template.h")
    source_path = Path(f"templates/class_{type.lower()}_template.cpp")

    if not header_path.exists():
        header_path = Path(f"templates/class_template.h")

    if header_path.exists():
        header = header_path.read_text()

        header = header.replace("CLASS_MACRO", "UCLASS")
        header = header.replace("CLASS_TYPE", f"{info["prefix"]}{type}")
        header = header.replace("CLASS_OPT", "")
        header = header.replace("CLASS_MAIN", "class")
        header = header.replace("ACCESS_COLON", ":")
        header = header.replace("ACCESS_MOD", "public")
        header = header.replace("CLASSNAME", raw_name)
        header = header.replace("MODULE_API", f"{module_name.upper()}_API")
        header = header.replace("FILENAME", class_name)

    if not source_path.exists():
        source_path = Path(f"templates/class_template.cpp")

    if source_path.exists():
        source = source_path.read_text()
        source = source.replace("CLASSNAME", raw_name)
        source = source.replace("FILENAME", class_name)

    output = Path(file_output)
    output.mkdir(parents=True, exist_ok=True)

    if header_path.exists():
        (output / f"{class_name}.h").write_text(header)
    if source_path.exists():
        (output / f"{class_name}.cpp").write_text(source)

    print(f"INFO: Created {type} class '{class_name}' in {file_output}")

def main():
    load_config()

    while True:
        try:
            command = input("> ").strip()

            if command == "exit" or command == "quit":
                break

            elif command == "help":
                print("Commands:")
                for key in command_info:
                    print(f"\t{key}\t {command_info[key]["desc"]}")

            elif command == "build_project":
                build_project()

            elif command == "compile":
                build_cpp()

            elif command.startswith("new"):
                args = command.split()

                if len(args) < 2:
                    print("INFO: 'new' needs at least 1 argument")
                    continue

                name = args[1]
                type = None

                if len(args) > 2:
                    type = args[2]
                generate_class(name,type,project_module,f"{project_root}/Source/{project_module}")

            else:
                print("Unknown command.")

        except KeyboardInterrupt:
            break

main()