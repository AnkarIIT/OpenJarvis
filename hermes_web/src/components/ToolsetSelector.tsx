import React, { useState } from "react"

export default function ToolsetSelector() {
  const [toolsets, setToolsets] = useState<string[]>([
    "jarvis-cli",
    "terminal",
    "vision",
    "skills",
    "file",
    "todo",
    "memory",
  ])
  const [availableToolsets, setAvailableToolsets] = useState<string[]>([])

  // Fetch available toolsets
  useEffect(() => {
    axios.get("/api/toolsets", { withCredentials: true })
      .then(response => {
        setAvailableToolsets(response.data.available_toolsets?.map(
          (ts: any) => ts.name || ts
        ) || [])
      })
      .catch(err => {
        console.error("Failed to load toolsets:", err)
      })
  }, [])

  const toggleToolset = (name: string) => {
    setToolsets(prev => {
      if (prev.includes(name)) {
        return prev.filter(ts => ts !== name)
      } else {
        return [...prev, name]
      }
    })
  }

  return (
    <div className="p-6">
      <h2 className="text-xl font-bold mb-6">Toolset Selector</h2>
      
      {/* Available toolsets */}
      <div className="mb-6">
        <h3 className="text-sm font-medium text-secondary-600 mb-2">Available Toolsets</h3>
        <div className="grid grid-cols-2 gap-2">
          {availableToolsets.map((ts) => (
            <div
              key={ts}
              className={`
                rounded border px-3 py-1 text-xs cursor-pointer select-none 
                ${toolsets.includes(ts) ? "bg-primary-100 text-primary-600" : "text-secondary-600"}
                hover:${toolsets.includes(ts) ? "bg-primary-100" : "hover:bg-secondary-100"}
              `}
              onClick={() => toggleToolset(ts)}
            >
              {ts}
            </div>
          ))}
        </div>
      </div>

      {/* Selected toolsets */}
      <div>
        <h3 className="text-sm font-medium text-secondary-600 mb-2">Selected ({toolsets.length})</h3>
        <div className="grid grid-cols-2 gap-2">
          {toolsets.map((ts) => (
            <div
              key={ts}
              className={`
                rounded border px-3 py-1 text-xs 
                bg-primary-100 text-primary-800
              `}
            >
              {ts}
              <button
                className="ml-2 text-xs text-primary-400 hover:text-primary-600"
                onClick={() => toggleToolset(ts)}
              >
                Remove
              </button>
            </div>
          ))}
        </div>
      </div>
    </div>
  )
}