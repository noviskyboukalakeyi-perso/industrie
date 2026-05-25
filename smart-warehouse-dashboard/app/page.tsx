"use client"

import { useState } from "react"
import { Sidebar } from "@/components/warehouse/sidebar"
import { PutToLightMode } from "@/components/warehouse/put-to-light-mode"
import { PickToLightMode } from "@/components/warehouse/pick-to-light-mode"
import { Tabs, TabsContent, TabsList, TabsTrigger } from "@/components/ui/tabs"
import { Package, PackageOpen } from "lucide-react"

export default function WarehouseDashboard() {
  const [scannedProductId, setScannedProductId] = useState<string>("")

  return (
    <div className="flex h-screen overflow-hidden">
      {/* Sidebar */}
      <Sidebar onQrScan={setScannedProductId} scannedProductId={scannedProductId} />

      {/* Main Content */}
      <main className="flex-1 overflow-auto p-6">
        <Tabs defaultValue="put" className="h-full flex flex-col">
          <TabsList className="grid w-full max-w-lg grid-cols-2 bg-secondary/50 border border-border">
            <TabsTrigger 
              value="put" 
              className="data-[state=active]:bg-neon-blue data-[state=active]:text-primary-foreground gap-2"
            >
              <Package className="h-4 w-4" />
              Mode Rangement (Put-to-Light)
            </TabsTrigger>
            <TabsTrigger 
              value="pick" 
              className="data-[state=active]:bg-neon-amber data-[state=active]:text-destructive-foreground gap-2"
            >
              <PackageOpen className="h-4 w-4" />
              Mode Récupération (Pick-to-Light)
            </TabsTrigger>
          </TabsList>

          <TabsContent value="put" className="flex-1 mt-6">
            <PutToLightMode scannedProductId={scannedProductId} />
          </TabsContent>

          <TabsContent value="pick" className="flex-1 mt-6">
            <PickToLightMode scannedProductId={scannedProductId} />
          </TabsContent>
        </Tabs>
      </main>
    </div>
  )
}
