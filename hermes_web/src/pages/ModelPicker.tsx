import React, { useState } from "react"
import axios from "axios"

interface Model {
  id: string
  provider: string
  max_tokens: number
  cost_per_1k: number
}

export default function ModelPicker() {
  const [models, setModels] = useState<Model[]>([])
  const [selectedModel, setSelectedModel] = useState<string>("anthropic/claude-sonnet-4")
  const [isLoading, setIsLoading] = useState(true)

  // Fetch models on mount
  useEffect(() => {
    axios.get("/api/models", { withCredentials: true })
      .then(response => {
        setModels(response.data.models || [])
        setSelectedModel(response.data.default || response.data.models[0]?.id || "")
        setIsLoading(false)
      })
      .catch(err => {
        console.error("Failed to load models:", err)
        setIsLoading(false)
      })
  }, [])

  const handleSelect = async (modelId: string) => {
    setSelectedModel(modelId)
    
    try {
      const response = await axios.post(
        "/api/models/select",
        { model: modelId },
        { withCredentials: true }
      )
      return response.data
    } catch (err) {
      console.error("Failed to select model:", err)
    }
  }

  if (isLoading) {
    return <div className="p-8">Loading models...</div>
  }

  return (
    <div className="p-6">
      <h2 className="text-xl font-bold mb-6">Model Selector</h2>
      
      <div className="space-y-4">
        {models.map((model) => (
          <div
            key={model.id}
            className={`
              rounded-lg border p-4 cursor-pointer transition-colors 
              ${selectedModel === model.id ? "bg-primary-100 border-primary-500" : "hover:bg-secondary-100"}
            `}
            onClick={() => handleSelect(model.id)}
          >
            <div className="flex justify-between align-items-start">
              <div>
                <h3 className="font-medium">{model.id}</h3>
                <p className="text-sm text-secondary-600">
                  {model.provider} • {model.max_tokens.toLocaleString()} max tokens
                </p>
              </div>
              <div className="text-right">
                <p className="text-xs text-secondary-500">
                  ${model.cost_per_1k.toFixed(2)} per 1K tokens
                </p>
              </div>
            </div>
          </div>
        ))}
      </div>
    </div>
  )
}