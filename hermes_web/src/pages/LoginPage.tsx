import React, { useState } from "react"
import axios from "axios"

export default function LoginPage() {
  const [email, setEmail] = useState("")
  const [password, setPassword] = useState("")
  const [error, setError] = useState<string | null>(null)
  const [isLoading, setIsLoading] = useState(false)

  const handleLogin = async (e: React.FormEvent) => {
    e.preventDefault()
    setIsLoading(true)
    setError(null)

    try {
      const response = await axios.post("/api/auth/login", { email, password }, {
        withCredentials: true
      })

      // Login successful - redirect to dashboard
      window.location.href = "/"
    } catch (err: any) {
      setError(err.response?.data?.detail || "Login failed. Please try again.")
      console.error("Login error:", err)
    } finally {
      setIsLoading(false)
    }
  }

  return (
    <div className="min-h-screen flex items-center justify-center bg-secondary-100 p-6">
      <div className="bg-white rounded-2xl p-8 shadow-2xl max-w-md w-full border border-secondary-200">
        <h2 className="text-2xl font-bold text-primary-600 mb-6 text-center">
          Hermes AI Login
        </h2>

        {error && (
          <div className="mb-4 p-3 rounded bg-red-100 text-red-800 text-sm">
            {error}
          </div>
        )}

        <form onSubmit={handleLogin} className="space-y-4">
          <div>
            <label className="block text-sm font-medium text-secondary-600 mb-2">
              Email
            </label>
            <input
              type="email"
              value={email}
              onChange={(e) => setEmail(e.target.value)}
              required
              className="w-full rounded-lg border p-2 focus:ring-2 focus:ring-primary-500 focus:border-primary-500 transition-colors"
              placeholder="name@company.com"
            />
          </div>

          <div>
            <label className="block text-sm font-medium text-secondary-600 mb-2">
              Password
            </label>
            <input
              type="password"
              value={password}
              onChange={(e) => setPassword(e.target.value)}
              required
              className="w-full rounded-lg border p-2 focus:ring-2 focus:ring-primary-500 focus:border-primary-500 transition-colors"
              placeholder="••••••••"
            />
          </div>

          <button
            type="submit"
            disabled={isLoading}
            className={`
              w-full py-3 rounded-lg bg-primary-600 text-white text-sm font-medium 
              hover:bg-primary-700 transition-colors 
              ${isLoading ? "opacity-50 cursor-not-allowed" : ""}
            `}
            aria-disabled={isLoading}
          >
            {isLoading ? "Signing in..." : "Sign In"}
          </button>
        </form>

        <p className="mt-6 text-xs text-secondary-500 text-center">
          Don't have an account? <a href="#" className="text-primary-600 hover underline">Register</a>
        </p>
      </div>
    </div>
  )
}