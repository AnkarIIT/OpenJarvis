import React, { useState } from "react"
import { Link } from "react-router-dom"

interface SidebarProps {
  profile: string
  onProfileChange: (profile: string) => void
  toolsets: string[]
  onToolsetToggle: (name: string) => void
  profiles: any[]
  onProfileSwitch: (profile: string) => void
}

export function Sidebar({ 
  profile, 
  onProfileChange, 
  toolsets, 
  onToolsetToggle, 
  profiles, 
  onProfileSwitch 
}: SidebarProps) {
  return (
    <div className="w-64 bg-white shadow-sm border-r border-secondary-200 flex flex-col h-screen">
      {/* Profile Section */}
      <div className="p-4 border-b border-secondary-200">
        <h2 className="text-sm font-medium text-secondary-600">Profile</h2>
        
        <select
          value={profile}
          onChange={(e) => {
            const newProfile = e.target.value
            onProfileChange(newProfile)
            onProfileSwitch(newProfile)
          }}
          className="mt-1 rounded border p-1 text-sm w-full"
        >
          <option value="default">Default</option>
          {profiles.map((p) => (
            <option key={p.name} value={p.name}>
              {p.name}
            </option>
          ))}
        </select>
      </div>

      {/* Toolsets Section */}
      <div className="p-4 border-b border-secondary-200">
        <h2 className="text-sm font-medium text-secondary-600">Tools</h2>
        
        {toolsets.map((ts) => (
          <div
            key={ts}
            className="mt-1 flex items-center gap-2"
          >
            <input
              type="checkbox"
              checked={true}
              onChange={(e) => onToolsetToggle(ts)}
              className="rounded w-4 h-4 text-primary-600"
            />
            <span className="text-sm text-secondary-700">{ts}</span>
          </div>
        ))}
      </div>

      {/* Models Section */}
      <div className="p-4 border-t border-secondary-200">
        <h2 className="text-sm font-medium text-secondary-600">Models</h2>
        
        <select
          value={profile}
          onChange={(e) => onProfileSwitch(e.target.value)}
          className="mt-1 rounded border p-1 text-sm w-full"
        >
          <option value="anthropic/claude-sonnet-4">Claude Sonnet 4</option>
          <option value="openai/gpt-4o-mini">GPT-4o Mini</option>
          <option value="openai/gpt-4o">GPT-4o</option>
          <option value="google/gemini-1.5-pro">Gemini 1.5 Pro</option>
        </select>
      </div>

      {/* Info Section */}
      <div className="p-4 text-xs text-secondary-500">
        <div>Hermes AI Assistant</div>
        <div>Version 0.1.0</div>
      </div>
    </div>
  )
}