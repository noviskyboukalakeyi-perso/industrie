"use client"

import { useState, useEffect } from "react"
import { Card, CardContent, CardHeader, CardTitle, CardDescription } from "@/components/ui/card"
import { Input } from "@/components/ui/input"
import { Label } from "@/components/ui/label"
import { Button } from "@/components/ui/button"
import { Switch } from "@/components/ui/switch"
import { fetchSystemConfig, updateSystemConfig, type SystemConfig } from "@/lib/warehouse-data"
import { Settings } from "lucide-react"

export function ConfigPanel() {
  const [ip, setIp] = useState("192.168.1.50")
  const [mock, setMock] = useState(true)
  const [loading, setLoading] = useState(true)
  const [saving, setSaving] = useState(false)
  const [message, setMessage] = useState<{ text: string; type: "success" | "error" } | null>(null)

  useEffect(() => {
    fetchSystemConfig()
      .then((cfg) => {
        setIp(cfg.esp32_ip || "192.168.1.50")
        setMock(cfg.mock_esp32 !== undefined ? cfg.mock_esp32 : true)
      })
      .catch((err) => console.error("Error loading config:", err))
      .finally(() => setLoading(false))
  }, [])

  const handleSave = async (e: React.FormEvent) => {
    e.preventDefault()
    setSaving(true)
    setMessage(null)
    try {
      await updateSystemConfig({ esp32_ip: ip.trim(), mock_esp32: mock })
      setMessage({ text: "Configuration enregistrée et appliquée avec succès !", type: "success" })
    } catch (err: any) {
      setMessage({ text: err.message || "Erreur lors de l'enregistrement", type: "error" })
    } finally {
      setSaving(false)
    }
  }

  if (loading) {
    return <p className="text-sm text-muted-foreground p-6">Chargement de la configuration...</p>
  }

  return (
    <Card className="bg-card border-border max-w-xl">
      <CardHeader>
        <CardTitle className="flex items-center gap-2 text-card-foreground">
          <Settings className="h-5 w-5 text-neon-blue" />
          Configuration Système Sans Fil & Simulation
        </CardTitle>
        <CardDescription>
          Pilotez dynamiquement la liaison Wi-Fi avec le microcontrôleur ESP32 de l'entrepôt.
        </CardDescription>
      </CardHeader>
      <CardContent>
        <form onSubmit={handleSave} className="space-y-6">
          <div className="space-y-2">
            <Label htmlFor="esp32-ip" className="text-sm font-medium text-foreground">Adresse IP de l'ESP32</Label>
            <Input 
              id="esp32-ip" 
              placeholder="192.168.1.50" 
              value={ip}
              onChange={(e) => setIp(e.target.value)}
              className="bg-input border-border"
            />
            <p className="text-xs text-muted-foreground">
              Saisissez l'adresse IP locale attribuée à votre carte ESP32 par le routeur Wi-Fi.
            </p>
          </div>

          <div className="flex items-center justify-between p-3 rounded-lg border border-border bg-secondary/20">
            <div className="space-y-1 pr-4">
              <Label htmlFor="mock-mode" className="text-sm font-medium text-foreground block">Mode Simulation (Sans Matériel)</Label>
              <span className="text-xs text-muted-foreground block">
                Activez ce mode si aucun ESP32 ou ruban LED n'est connecté. Les commandes HTTP seront simulées dans les logs de l'API.
              </span>
            </div>
            <Switch 
              id="mock-mode"
              checked={mock}
              onCheckedChange={setMock}
            />
          </div>

          {message && (
            <div className={`p-3 rounded-md text-sm ${message.type === 'success' ? 'bg-neon-green/10 text-neon-green border border-neon-green/30' : 'bg-destructive/10 text-destructive border border-destructive/30'}`}>
              {message.text}
            </div>
          )}

          <Button type="submit" disabled={saving} className="bg-neon-blue text-primary-foreground hover:bg-neon-blue/90 w-full">
            {saving ? "Enregistrement..." : "Enregistrer la Configuration"}
          </Button>
        </form>
      </CardContent>
    </Card>
  )
}
