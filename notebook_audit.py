"""Inspect committed Jupyter notebooks without importing or executing their code."""
import argparse
import json
import hashlib
from pathlib import Path

def inspect(path):
    path=Path(path)
    raw=path.read_bytes()
    doc=json.loads(raw.decode("utf-8-sig"))
    if not isinstance(doc,dict) or doc.get("nbformat")!=4 or not isinstance(doc.get("cells"),list):
        raise ValueError("Expected a version 4 notebook")
    code_cells=0
    saved_output_cells=0
    executed_cells=0
    errors=[]
    inconsistent=[]
    external_paths=set()
    for index,cell in enumerate(doc["cells"],1):
        if not isinstance(cell,dict):
            raise ValueError("Invalid cell at position "+str(index))
        if cell.get("cell_type")!="code":
            continue
        code_cells+=1
        source=cell.get("source","")
        if isinstance(source,list) and all(isinstance(line,str) for line in source):
            source="".join(source)
        outputs=cell.get("outputs",[])
        if not isinstance(source,str) or not isinstance(outputs,list):
            raise ValueError("Invalid code cell at position "+str(index))
        count=cell.get("execution_count")
        if count is not None:
            if type(count) is not int or count<0:
                raise ValueError("Invalid execution count at position "+str(index))
            executed_cells+=1
        elif outputs:
            inconsistent.append(index)
        if outputs:
            saved_output_cells+=1
        for output in outputs:
            if not isinstance(output,dict):
                raise ValueError("Invalid output at position "+str(index))
            if output.get("output_type")=="error":
                errors.append({"cell":index,"error_type":output.get("ename","unknown")})
        for location in ("/kaggle/input","/kaggle/working"):
            if location in source:
                external_paths.add(location)
    return {"notebook":path.name,"sha256":hashlib.sha256(raw).hexdigest(),
            "outputs_without_execution_count":inconsistent,"code_cells":code_cells,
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
