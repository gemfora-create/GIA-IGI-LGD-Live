
"use client"

import type React from "react"
import { useState, useRef } from "react"
import { Button } from "../../ui/button"
import {
  Card,
  CardContent,
  CardDescription,
  CardHeader,
  CardTitle,
} from "../../ui/card"
import { Upload } from "lucide-react"
import { pdf } from "@react-pdf/renderer"
import IGIReportContent from "./IGIReportContent"
import { toast } from "sonner"
import { Label } from "../../ui/label"
import { Input } from "../../ui/input"
import { apiClient } from "../../../lib/apiClient"

interface LBDResponse {
  success?: boolean
  page_width?: number
  page_height?: number
  data?: Record<string, any>
  report_number?: string
  images?: Record<string, string>
  image_urls?: Record<string, string>
}

export default function LBDReportsSection() {
  const [clientName, setClientName] = useState("")
  const [submitOpacity, setSubmitOpacity] = useState(1)
  const [naturalDiamondCleanup, setNaturalDiamondCleanup] =
    useState(false)

  const [uploadedFile, setUploadedFile] = useState<File | null>(null)
  const [isLoading, setIsLoading] = useState(false)
  const [loadingProgress, setLoadingProgress] = useState(0)
  const [loadingStatus, setLoadingStatus] = useState<string>("idle")

  const fileInputRef = useRef<HTMLInputElement>(null)

  const submitOptions = [
    { label: "25%", opacity: 0.25 },
    { label: "50%", opacity: 0.5 },
    { label: "75%", opacity: 0.75 },
    { label: "80%", opacity: 0.80 },
    { label: "85%", opacity: 0.85 },
    { label: "100%", opacity: 1 },
  ]

  const handleFileUpload = (
    event: React.ChangeEvent<HTMLInputElement>
  ) => {
    const file = event.target.files?.[0]

    if (file) {
      if (file.type !== "application/pdf") {
        toast.error("Invalid file type. Please upload a PDF file.")
        event.target.value = ""
        return
      }

      setUploadedFile(file)
      toast.success("PDF file selected successfully")
    }
  }

  const handleSubmit = async (event: React.FormEvent) => {
    event.preventDefault()

    if (!uploadedFile) {
      toast.error("Please upload a PDF file")
      return
    }

    if (!clientName.trim()) {
      toast.error("Please enter a client name")
      return
    }

    setIsLoading(true)
    setLoadingStatus("uploading")
    setLoadingProgress(20)

    try {
      const response = (await apiClient.extractLBDReportImages(
        uploadedFile,
        {
          naturalDiamondCleanup,

          onUploadProgress: (progressEvent?: any) => {
            if (!progressEvent?.total) return

            const percent = Math.round(
              (progressEvent.loaded / progressEvent.total) * 100
            )

            setLoadingProgress(Math.min(percent, 80))
          },
        }
      )) as LBDResponse

      console.log("[v0] IGI Report Data:", response)

      if (!response) {
        throw new Error("No response received from API.")
      }

      if (!response.images) {
        throw new Error("No images returned from API.")
      }

      const requiredPages = [
        "page1",
        "page2",
        "page3",
        "page4",
      ]

      for (const page of requiredPages) {
        if (!response.images[page]) {
          throw new Error(`${page} image is missing`)
        }
      }

      setLoadingStatus("generating")
      setLoadingProgress(85)

      const API_BASE_URL = (
        process.env.NEXT_PUBLIC_API_BASE_URL ||
        "http://localhost:8000"
      ).replace(/\/+$/, "")

      const reportData = response.data || {}

      const rawImageUrls =
        response.image_urls || response.images || {}

      const absoluteImageUrls = Object.fromEntries(
        Object.entries(rawImageUrls).map(([key, value]) => [
          key,
          typeof value === "string" && value.startsWith("/")
            ? `${API_BASE_URL}${value}`
            : value,
        ])
      )

      const mergedData: Record<string, any> = {
        ...reportData,
        clientName: clientName.trim(),
        report_number:
          response.report_number || reportData.report_number,
        images: response.images,
        image_urls: absoluteImageUrls,
      }

      console.log("[v0] Merged Report Data:", mergedData)
      console.log("[v0] Image URLs:", mergedData.image_urls)

      // Generate PDF directly from IGIReportContent.
      // IGIReportContent must return a valid Document component.

      const blob = await pdf(
        <IGIReportContent
          data={mergedData}
          backgroundImage="/igi-report-template.jpg"
          opacity={submitOpacity}
        />
      ).toBlob()

      setLoadingProgress(95)

      // Generate PDF download link

      const url = URL.createObjectURL(blob)
      const link = document.createElement("a")

      link.href = url

      const currentDate = new Date()

      const day = String(currentDate.getDate()).padStart(2, "0")
      const month = String(currentDate.getMonth() + 1).padStart(
        2,
        "0"
      )
      const year = currentDate.getFullYear()

      const formattedDate = `${day}-${month}-${year}`

      const safeClientName = clientName
        .trim()
        .replace(/[^\w-]+/g, "_")

      link.download = `IGI_Report_${safeClientName}_${formattedDate}.pdf`

      document.body.appendChild(link)
      link.click()
      document.body.removeChild(link)

      // Allow browser to start downloading before revoking URL.
      setTimeout(() => URL.revokeObjectURL(url), 1000)

      setLoadingProgress(100)
      setLoadingStatus("complete")

      toast.success(
        "IGI report generated and downloaded successfully!"
      )

      // Reset form after successful generation

      setTimeout(() => {
        setClientName("")
        setUploadedFile(null)
        setNaturalDiamondCleanup(false)
        setSubmitOpacity(1)

        if (fileInputRef.current) {
          fileInputRef.current.value = ""
        }

        setLoadingStatus("idle")
        setLoadingProgress(0)
      }, 1500)

    } catch (error: any) {
      console.error("[v0] IGI Report Error:", error)

      toast.error(
        error?.message ||
          "Failed to generate IGI report. Please ensure the backend is running and the PDF is valid."
      )

      setLoadingStatus("idle")
      setLoadingProgress(0)

    } finally {
      setIsLoading(false)
    }
  }

  const isFormComplete =
    uploadedFile && clientName.trim().length > 0

  return (
    <div className="space-y-4">

      {/* Loading Overlay */}

      {isLoading && (
        <div className="fixed inset-0 z-50 flex items-center justify-center bg-background/80 backdrop-blur-sm">
          <div className="text-center space-y-4">

            <div className="w-16 h-16 border-4 border-primary/20 border-t-primary rounded-full animate-spin mx-auto" />

            <div className="space-y-2">

              <h3 className="text-lg font-semibold text-foreground">
                {loadingStatus === "uploading" && "Uploading PDF"}
                {loadingStatus === "generating" && "Generating Report"}
                {loadingStatus === "complete" && "Complete"}
              </h3>

              <p className="text-sm text-muted-foreground">
                {loadingStatus === "uploading" &&
                  "Processing your PDF and extracting data..."}

                {loadingStatus === "generating" &&
                  "Creating IGI report PDF..."}

                {loadingStatus === "complete" &&
                  "Your report is being downloaded..."}
              </p>

              <div className="w-48 h-2 bg-border rounded-full overflow-hidden mx-auto">
                <div
                  className="h-full bg-primary transition-all duration-300"
                  style={{
                    width: `${loadingProgress}%`,
                  }}
                />
              </div>

              <p className="text-xs text-muted-foreground">
                {loadingProgress}%
              </p>

            </div>
          </div>
        </div>
      )}

      {/* Main Card */}

      <Card>

        <CardHeader>
          <CardTitle>
            LBD Diamonds Report Generator
          </CardTitle>

          <CardDescription>
            Upload a PDF document and enter client name to generate
            an IGI-formatted diamonds report (14 × 8.5 inches).
          </CardDescription>
        </CardHeader>

        <CardContent className="space-y-6">

          <form
            onSubmit={handleSubmit}
            className="space-y-6"
          >

            {/* Client Name */}

            <div className="space-y-2">

              <Label
                htmlFor="clientName"
                className="text-sm font-medium"
              >
                Client Name
              </Label>

              <Input
                id="clientName"
                type="text"
                placeholder="Enter client name"
                value={clientName}
                onChange={(e) =>
                  setClientName(e.target.value)
                }
                disabled={isLoading}
                className="transition-all focus:shadow-soft"
              />

              <p className="text-xs text-muted-foreground">
                This name will be added to the generated report.
              </p>

            </div>

            {/* PDF Upload */}

            <div className="space-y-2">

              <Label
                htmlFor="pdf-upload"
                className="text-sm font-medium"
              >
                PDF Document
              </Label>

              <div className="border-2 border-dashed border-border rounded-lg p-6 text-center hover:bg-accent/50 transition-colors">

                <input
                  id="pdf-upload"
                  type="file"
                  accept=".pdf,application/pdf"
                  ref={fileInputRef}
                  onChange={handleFileUpload}
                  className="hidden"
                  disabled={isLoading}
                />

                <Label
                  htmlFor="pdf-upload"
                  className="cursor-pointer flex flex-col items-center gap-2"
                >

                  <Upload className="w-8 h-8 text-muted-foreground" />

                  <span className="text-sm font-medium">
                    {uploadedFile
                      ? "Change PDF file"
                      : "Click to upload PDF"}
                  </span>

                  <span className="text-xs text-muted-foreground">
                    PDF files only
                  </span>

                </Label>

              </div>

              {uploadedFile && (
                <div className="flex items-center gap-2 p-3 bg-green-50 border border-green-200 rounded-lg dark:bg-green-900/20 dark:border-green-800">

                  <span className="text-sm text-green-700 dark:text-green-300">
                    {uploadedFile.name}
                  </span>

                </div>
              )}

            </div>

            {/* Natural Diamond Cleanup */}

            <div className="flex items-start gap-3 rounded-lg border border-border bg-accent/30 p-4">

              <input
                id="natural-diamond-cleanup"
                type="checkbox"
                checked={naturalDiamondCleanup}
                onChange={(event) =>
                  setNaturalDiamondCleanup(event.target.checked)
                }
                disabled={isLoading}
                className="mt-1 h-4 w-4 accent-primary"
              />

              <div className="space-y-1">

                <Label
                  htmlFor="natural-diamond-cleanup"
                  className="font-medium"
                >
                  Apply extra cleanup to Natural Diamond reports
                </Label>

                <p className="text-xs text-muted-foreground">
                  When enabled, removes ELECTRONIC COPY from page 1
                  and the COLOR/CLARITY chart plus IGI seal from
                  page 3. The backend must verify that the uploaded
                  PDF is a NATURAL DIAMOND report.
                </p>

              </div>
            </div>

            {/* Submit Report Intensity */}

            <div className="space-y-2 rounded-lg border border-border bg-accent/30 p-4">

              <p className="text-sm font-medium">
                Submit report intensity
              </p>

              <div className="grid grid-cols-2 gap-2 sm:grid-cols-4">

                {submitOptions.map((option) => (
                  <Button
                    key={option.label}
                    type="button"
                    variant={
                      submitOpacity === option.opacity
                        ? "default"
                        : "outline"
                    }
                    onClick={() =>
                      setSubmitOpacity(option.opacity)
                    }
                    disabled={isLoading}
                  >
                    Submit Report {option.label}
                  </Button>
                ))}

              </div>

              <p className="text-xs text-muted-foreground">
                100% keeps the original appearance.
              </p>

            </div>

            {/* Generate Button */}

            <Button
              type="submit"
              className="w-full"
              disabled={!isFormComplete || isLoading}
            >
              {isLoading
                ? "Processing..."
                : "Generate IGI Report"}
            </Button>

          </form>

          {!isFormComplete && (
            <p className="text-xs text-amber-600 dark:text-amber-400">
              ⚠️ Please fill in both the client name and upload a
              PDF file to proceed.
            </p>
          )}

        </CardContent>
      </Card>

    </div>
  )
}
