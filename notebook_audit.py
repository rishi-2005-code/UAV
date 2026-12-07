"""Inspect committed Jupyter notebooks without importing or executing their code."""
import argparse
import json
from pathlib import Path

def inspect(path):
    path=Path(path)
    doc=json.loads(path.read_text(encoding="utf-8"))
    if doc.get("nbformat")!=4 or not isinstance(doc.get("cells"),list):
        raise ValueError("Expected a version 4 notebook")
    code_cells=0
    saved_output_cells=0
    executed_cells=0
    errors=[]
    external_paths=set()
    for index,cell in enumerate(doc["cells"],1):
        if cell.get("cell_type")!="code":
            continue
        code_cells+=1
        source=cell.get("source","")
        source="".join(source) if isinstance(source,list) else source
        outputs=cell.get("outputs",[])
        if not isinstance(source,str) or not isinstance(outputs,list):
            raise ValueError("Invalid code cell at position "+str(index))
        if cell.get("execution_count") is not None:
            executed_cells+=1
        if outputs:
            saved_output_cells+=1
        for output in outputs:
            if output.get("output_type")=="error":
                errors.append({"cell":index,"error_type":output.get("ename","unknown")})
        for location in ("/kaggle/input","/kaggle/working"):
            if location in source:
                external_paths.add(location)
    return {"notebook":path.name,"code_cells":code_cells,
            "executed_cells":executed_cells,"saved_output_cells":saved_output_cells,
            "saved_errors":errors,"external_paths":sorted(external_paths)}

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("paths",nargs="*",type=Path)
    args=parser.parse_args()
    paths=args.paths or sorted(Path(".").glob("*.ipynb"))
    if not paths:
        parser.error("No notebooks found")
    reports=[inspect(path) for path in paths]
    print(json.dumps(reports,indent=2))
    return int(any(r["saved_errors"] for r in reports))

if __name__=="__main__":
    raise SystemExit(main())
