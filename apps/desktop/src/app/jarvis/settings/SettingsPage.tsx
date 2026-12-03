import React, { useState } from "react";
import { useChatStore } from "../lib/chatStore";
import type { Session } from "../chat/types";

interface SettingsPageProps {
  onSave?: () => void;
  onBack?: () => void;
}

export default function SettingsPage({ onSave, onBack }: SettingsPageProps) {
  const { settings, saveSettings, getAgentName } = useChatStore();
  const [name, setName] = useState(settings.name || "");
  const [theme, setTheme] = useState(settings.theme || "system");
  const [activeSurface, setActiveSurface] = useState("cache");

  const handleNameChange = (e: React.ChangeEvent<HTMLInputElement>) => {
    setName(e.target.value);
  };

  const handleNameSave = () => {
    saveSettings({ name: name.trim() || "Jarvis" });
  };

  const handleThemeChange = (e: React.ChangeEvent<HTMLSelectElement>) => {
    const value = e.target.value;
    setTheme(value);
    saveSettings({ theme: value });
    // Apply theme to document
    document.documentElement.setAttribute("data-theme", value);
  };

  const handlePetToggle = (enabled: boolean) => {
    saveSettings({ petEnabled: enabled });
  };

  return (
    <div className="settings-page">
      <div className="settings-header">
        <h1>Settings</h1>
        <p className="settings-subtitle">
          Customize Jarvis to your preferences.
        </p>
      </div>

      <div className="settings-grid">
        {/* Agent Name */}
        <div className="settings-card">
          <div className="settings-card-header">
            <h2>Agent Name</h2>
            <span className="settings-card-description">
              What should Jarvis be called?
            </span>
          </div>
          <div className="settings-input-group">
            <label htmlFor="agent-name">Name</label>
            <div className="name-preview">
              <span className="name-display">
                <span className="name-greeting">Hey, I'm</span>
                <span className="name-value">{name || settings.name || "Jarvis"}</span>
              </span>
            </div>
            <input
              id="agent-name"
              type="text"
              placeholder="Enter agent name"
              value={name}
              onChange={handleNameChange}
              onBlur={handleNameSave}
            />
            <button onClick={handleNameSave} className="settings-save-btn">
              Save
            </button>
          </div>
        </div>

        {/* Theme */}
        <div className="settings-card">
          <div className="settings-card-header">
            <h2>Theme</h2>
            <span className="settings-card-description">
              Choose your preferred theme.
            </span>
          </div>
          <div className="settings-input-group">
            <label htmlFor="theme">Theme Mode</label>
            <select
              id="theme"
              value={theme}
              onChange={handleThemeChange}
              className="settings-select"
            >
              <option value="system">System Default (auto)</option>
              <option value="dark">Dark</option>
              <option value="light">Light</option>
            </select>
          </div>
          <p className="settings-hint">
            System default follows your OS theme preference.
          </p>
        </div>

        {/* Pet / Voice Companion */}
        <div className="settings-card">
          <div className="settings-card-header">
            <h2>Voice Companion (Pet)</h2>
            <span className="settings-card-description">
              Always-on voice assistant with speaker.
            </span>
          </div>
          <div className="settings-input-group">
            <label className="switch-label">
              <span className="switch-text">
                <span className="switch-text-left">Off</span>
                <span className="switch-text-right">On</span>
              </span>
              <label className="switch">
                <input
                  type="checkbox"
                  checked={settings.petEnabled || false}
                  onChange={(e) => {
                    if (e.target.checked) {
                      // Mic permission is required - prompt if not granted
                      if (!navigator.permissions || !navigator.permissions.query) {
                        // If permission API not available, ask for permission
                        navigator.mediaDevices.getUserMedia({ audio: true })
                          .then(() => {
                            saveSettings({ petEnabled: true });
                          })
                          .catch(err => {
                            alert("Microphone permission required to enable the pet. Please grant mic access in your browser settings.");
                          });
                      } else {
                        navigator.permissions.query({ name: "microphone" })
                          .then(perm => {
                            if (perm.state === "granted") {
                              saveSettings({ petEnabled: true });
                            } else if (perm.state === "prompt") {
                              // Show a more prominent permission request
                              perm.onchange = () => {
                                if (perm.state === "granted") {
                                  saveSettings({ petEnabled: true });
                                }
                              };
                            } else {
                              alert("Microphone permission is required for the voice companion. Please allow access in your browser settings.");
                            }
                          });
                      }
                    } else {
                      saveSettings({ petEnabled: false });
                    }
                  }}
                  disabled={!settings.petEnabled}
                />
                <span className="switch-slider" />
              </label>
            </label>
            <p className="settings-hint">
              {settings.petEnabled
                ? "Pet is running. You can toggle it off anytime."
                : "Enable the voice companion. Microphone permission will be requested."}
            </p>
          </div>
        </div>

        {/* Pet Customization */}
        <div className="settings-card">
          <div className="settings-card-header">
            <h2>Pet Customization</h2>
            <span className="settings-card-description">
              Personalize your voice companion.
            </span>
          </div>
          <div className="settings-input-group">
            <label htmlFor="pet-voice">Voice</label>
            <select
              id="pet-voice"
              className="settings-select"
              defaultValue={settings.petVoice || "en-US-SteffanDivineNeural"}
            >
              <option value="en-US-SteffanDivineNeural">Female (Steffan)</option>
              <option value="en-US-GuyNeural">Male (Guy)</option>
              <option value="en-US-EmmaNeural">Female (Emma)</option>
              <option value="en-US-AriaNeural">Female (Aria)</option>
              <option value="en-US-ChristopherNeural">Male (Christopher)</option>
            </select>
          </div>
          <div className="settings-input-group">
            <label htmlFor="pet-wakeword">Wake Word</label>
            <input
              id="pet-wakeword"
              type="text"
              placeholder="e.g., Hey Jarvis"
              value={settings.petWakeWord || "Hey Jarvis"}
              onChange={(e) => saveSettings({ petWakeWord: e.target.value })}
            />
          </div>
          <div className="settings-input-group">
            <label htmlFor="pet-response">Response Style</label>
            <select
              id="pet-response"
              className="settings-select"
              defaultValue={settings.petResponseStyle || "friendly"}
            >
              <option value="friendly">Friendly & Warm</option>
              <option value="professional">Professional & Direct</option>
              <option value="casual">Casual & Conversational</option>
              <option value="sweet">Sweet & Cheerful</option>
              <option value="witty">Witty & Playful</option>
            </select>
          </div>
        </div>

        {/* Privacy */}
        <div className="settings-card">
          <div className="settings-card-header">
            <h2>Data Control</h2>
            <span className="settings-card-description">
              Manage your data and privacy.
            </span>
          </div>
          <div className="settings-actions">
            <button className="settings-danger-btn" onClick={() => {}}>
              Clear All Chat History
            </button>
            <button className="settings-secondary-btn" onClick={() => {}}>
              Export Data
            </button>
            <button className="settings-secondary-btn" onClick={() => {}}>
              Delete Saved Data
            </button>
          </div>
        </div>

        {/* About */}
        <div className="settings-card">
          <div className="settings-card-header">
            <h2>About</h2>
            <span className="settings-card-description">
              Information about Jarvis.
            </span>
          </div>
          <div className="settings-about">
            <p><strong>Version:</strong> 1.0.0</p>
            <p><strong>Platform:</strong> Desktop</p>
            <p><strong>Powered by:</strong> Jarvis AI Backend</p>
          </div>
        </div>

        {/* API Keys (for cloud AI services) */}
        <div className="settings-card">
          <div className="settings-card-header">
            <h2>Cloud AI Provider Keys</h2>
            <span className="settings-card-description">
              Configure API keys for cloud AI providers (optional).
            </span>
          </div>
          <div className="settings-input-group">
            <label htmlFor="openai-key">OpenAI API Key</label>
            <input
              id="openai-key"
              type="password"
              placeholder="sk-..."
              value={settings.openaiKey || ""}
              onChange={(e) => saveSettings({ openaiKey: e.target.value })}
            />
          </div>
          <div className="settings-input-group">
            <label htmlFor="anthropic-key">Anthropic API Key</label>
            <input
              id="anthropic-key"
              type="password"
              placeholder="sk-ant-..."
              value={settings.anthropicKey || ""}
              onChange={(e) => saveSettings({ anthropicKey: e.target.value })}
            />
          </div>
          <div className="settings-input-group">
            <label htmlFor="gemini-key">Google Gemini API Key</label>
            <input
              id="gemini-key"
              type="password"
              placeholder="AIza..."
              value={settings.geminiKey || ""}
              onChange={(e) => saveSettings({ geminiKey: e.target.value })}
            />
          </div>
          <p className="settings-hint">
            API keys are stored locally and used to send requests to cloud AI providers.
            Your Jarvis app runs locally for privacy.
          </p>
        </div>

        {/* AI Provider Selection */}
        <div className="settings-card">
          <div className="settings-card-header">
            <h2>AI Provider</h2>
            <span className="settings-card-description">
              Choose which cloud AI provider to use (if you have API keys).
            </span>
          </div>
          <div className="settings-input-group">
            <label htmlFor="ai-provider">Provider</label>
            <select
              id="ai-provider"
              className="settings-select"
              defaultValue={settings.aiProvider || "local"}
              onChange={(e) => saveSettings({ aiProvider: e.target.value })}
            >
              <option value="local">Local AI (default)</option>
              <option value="openai">OpenAI</option>
              <option value="anthropic">Anthropic (Claude)</option>
              <option value="gemini">Google Gemini</option>
            </select>
          </div>
          <p className="settings-hint">
            Select a provider to route your chats through their AI. Requires an API key.
          </p>
        </div>
      </div>
    </div>
  );
}
