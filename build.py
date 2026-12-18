from pathlib import Path

import json
import subprocess

project_name = ""
project_module = ""
project_root = ""
uproject_path = ""
ue_path = ""
template_dir_name = "ue_generator_templates"

class_prefixes = {
    "A": "Actor",
    "U": "Object",
    "F": "Struct",
    "E": "Enum",
    "I": "Interface"
}

def load_config():
    global project_name,project_root,project_module,uproject_path,ue_path

    try:
        with open("ue_build_config.json", "r") as file:
            config = json.load(file)
            project_name = config["Project"]["Name"]
            project_root = config["Project"]["Root"]

            project_module = config["Module"]["Name"]

            if project_root == ".":
                project_root = Path.cwd()

            uproject_path = f"{project_root}/{project_name}.uproject"
            ue_path = config["Engine"]["Path"]
    except:
        print("ERROR: Could not open ue_build_config.json")

command_info = {
    "build_project": {
        "desc": "Build UE project."
    },
    "compile": {
        "desc": "Compile UE project."
    },
    "load_config": {
        "desc": "Reload config file."
    },
    "new": {
        "desc": "Create a new class, e.g new class_name parent_class"
    },
    "exit": {
        "desc": "Exits script. Alias 'quit'"
    }
}

def build_project():
    subprocess.run([
        f"{ue_path}/Engine/Binaries/DotNET/UnrealBuildTool.exe",
        "-projectfiles",
        f"-project={uproject_path}"
    ])

def compile_project():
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

    header_template = None
    source_template = None

    target_header_template = Path(f"{template_dir_name}/class_{type.lower()}_template.h")
    target_source_template = Path(f"{template_dir_name}/class_{type.lower()}_template.cpp")

    if not target_header_template.exists():
        header_template = Path(f"{template_dir_name}/class_template.h")
    elif target_header_template.exists():
        header_template = target_header_template

    if header_template.exists():
        header = header_template.read_text()

        header = header.replace("CLASS_MACRO", "UCLASS")
        header = header.replace("CLASS_TYPE", f"{info["prefix"]}{type}")
        header = header.replace("CLASS_OPT", "")
        header = header.replace("CLASS_MAIN", "class")
        header = header.replace("ACCESS_COLON", ":")
        header = header.replace("ACCESS_MOD", "public")
        header = header.replace("CLASSNAME", raw_name)
        header = header.replace("MODULE_API", f"{module_name.upper()}_API")
        header = header.replace("FILENAME", class_name)

    if not target_header_template.exists() and not target_source_template.exists():
        source_template = Path(f"{template_dir_name}/class_template.cpp")
    elif target_source_template.exists():
        source_template = target_source_template

    if source_template != None and source_template.exists():
        source = source_template.read_text()
        source = source.replace("CLASSNAME", raw_name)
        source = source.replace("FILENAME", class_name)

    output = Path(file_output)
    output.mkdir(parents=True, exist_ok=True)

    if header_template.exists():
        (output / f"{class_name}.h").write_text(header)
    if source_template != None and source_template.exists():
        (output / f"{class_name}.cpp").write_text(source)

    class_suffix = ""
    class_type_name = ""

    match type:
        case "Enum":
            class_suffix = ""
            class_type_name = type.lower()
        case "Struct":
            class_suffix = ""
            class_type_name = type.lower()
        case _:
            class_suffix = " class"
            class_type_name = type

    print(f"INFO: Created {class_type_name}{class_suffix} '{class_name}' in {file_output}")

def main():
    load_config()

    while True:
        try:
            command = input("> ").strip()

            if command.startswith("new"):
                args = command.split()

                if len(args) < 2:
                    print("INFO: 'new' needs at least 1 argument")
                    continue

                name = args[1]
                type = None

                if len(args) > 2:
                    type = args[2]

                generate_class(name,type,project_module,f"{project_root}/Source/{project_module}")

            elif command == "build_project":
                build_project()
            elif command == "compile":
                compile_project()
            elif command == "exit" or command == "quit":
                break
            elif command == "load_config":
                load_config()
            elif command == "help":
                print("Commands:")
                for key in command_info:
                    print(f"\t{key}\t {command_info[key]["desc"]}")
            else:
                print(f"ERROR: Unknown command '{command}'.")

        except KeyboardInterrupt:
            break

main()