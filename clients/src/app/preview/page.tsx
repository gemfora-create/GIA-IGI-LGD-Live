"use client";

import dynamic from "next/dynamic";
import { Font, PDFViewer } from "@react-pdf/renderer";
import CenterReportPDF from "@/components/pdfToReport/MiniReports/CenterReportPDF";
import sampleDatamini from "@/data/sampledata-mini";

// Keep the fonts used by CenterReportPDF available when this preview route
// is opened independently of the normal MiniReports generator.
Font.register({
  family: "DINPro",
  fonts: [
    { src: "/fonts/DINPro-Light_13935.ttf", fontWeight: "normal" },
    { src: "/fonts/DINPro-Medium_13936.ttf", fontWeight: "bold" },
  ],
});
Font.register({ family: "OCR", src: "/fonts/OCR-a___.ttf" });

// This image should exist in the Next.js public directory.
// It matches the template path used by InvoicePDFMini.tsx.
const CENTER_REPORT_BACKGROUND = "/photo_2026-10-15_15-58-06.jpg";

const MiniCenterReportPreviewPage = () => {
  const report = sampleDatamini.reports?.[0];

  if (!report) {
    return (
      <main className="min-h-screen p-6">
        <h1 className="text-xl font-semibold">Mini Center Report Preview</h1>
        <p className="mt-3 text-sm text-red-600">
          No sample mini-report data was found in data/sampledata-mini.
        </p>
      </main>
    );
  }

  return (
    <main className="min-h-screen bg-slate-100 p-4 md:p-8">
      <div className="mx-auto max-w-7xl space-y-4">
        <header>
          <h1 className="text-2xl font-semibold text-slate-900">
            Mini Center Report Preview
          </h1>
          <p className="mt-1 text-sm text-slate-600">
            Previewing CenterReportPDF at its configured page size of 632 × 357
            PDF points.
          </p>
        </header>

        <div className="overflow-hidden rounded-lg border border-slate-300 bg-white shadow-sm">
          <PDFViewer
            showToolbar
            style={{
              display: "flex",
              width: "100%",
              height: "calc(100vh - 170px)",
              minHeight: "420px",
              border: 0,
            }}
          >
            <CenterReportPDF
              report={report}
              imageSrc={CENTER_REPORT_BACKGROUND}
              opacity={1}
            />
          </PDFViewer>
        </div>
      </div>
    </main>
  );
};

export default dynamic(() => Promise.resolve(MiniCenterReportPreviewPage), {
  ssr: false,
});
