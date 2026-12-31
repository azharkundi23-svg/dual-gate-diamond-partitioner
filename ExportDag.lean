import Lean
open Lean

/-- Emit declaration dependency edges as NDJSON directly from compiled .olean modules -/
def main (args : List String) : IO Unit := do
  initSearchPath (← findSysroot)
  let modName := match args with
    | m :: _ => m.toName
    | []     => `Main
  let env ← importModules #[{ module := modName }] {}
  let stdout ← IO.getStdout
  for (name, cinfo) in env.constants.map₂.toList do
    if !name.isInternal then
      let deps := cinfo.getUsedConstantsAsSet.toList.filter (!fun d => d.isInternal)
      let depJson := String.intercalate "," (deps.map fun d => s!"\"{d}\"")
      stdout.putStrLn s!"\{\"name\":\"{name}\",\"deps\":[{depJson}]}"
