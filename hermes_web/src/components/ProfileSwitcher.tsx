import React, { useState } from "react"
import axios from "axios"

export default function ProfileSwitcher() {
  const [profiles, setProfiles] = useState<string[]>(["default"])
  const [selectedProfile, setSelectedProfile] = useState<string>("default")
  const [isLoading, setIsLoading] = useState(true)

  // Fetch profiles on mount
  useEffect(() => {
    axios.get("/api/profiles", { withCredentials: true })
      .then(response => {
        setProfiles(response.data.profiles?.map((p: any) => p.name) || ["default"])
        setSelectedProfile(response.data.default_profile || "default")
        setIsLoading(false)
      })
      .catch(err => {
        console.error("Failed to load profiles:", err)
        setProfiles(["default"])
        setSelectedProfile("default")
        setIsLoading(false)
      })
  }, [])

  const handleSwitch = async (profile: string) => {
    setSelectedProfile(profile)
    
    try {
      const response = await axios.post(
        "/api/profiles/switch",
        { profile, session_id: localStorage.getItem("hermes_session_id") || "default" },
        { withCredentials: true }
      )
      return response.data
    } catch (err) {
      console.error("Failed to switch profile:", err)
    }
  }

  if (isLoading) {
    return <div className="p-8">Loading profiles...</div>
  }

  return (
    <div className="p-6">
      <h2 className="text-xl font-bold mb-6">Profile Switcher</h2>
      
      <div className="space-y-4">
        {profiles.map((profileName) => (
          <div
            key={profileName}
            className={`
              rounded-lg border p-4 cursor-pointer transition-colors 
              ${selectedProfile === profileName ? "bg-primary-100 border-primary-500" : "hover:bg-secondary-100"}
              mb-2
            `}
            onClick={() => handleSwitch(profileName)}
          >
            <h3 className="font-medium">{profileName}</h3>
            <p className="text-xs text-secondary-500">
              {profileName === "default" ? "Default profile" : "Custom profile"}
            </p>
          </div>
        ))}
      </div>

      <button
        onClick={handleSwitch}
        className="w-full py-2 rounded-lg bg-primary-600 text-white text-sm font-medium hover:bg-primary-700 transition-colors"
        disabled={isLoading}
      >
        {isLoading ? "Switching..." : `Switch to ${selectedProfile}`}
      </button>
    </div>
  )
}