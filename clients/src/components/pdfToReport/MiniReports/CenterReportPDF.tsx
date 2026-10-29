/* eslint-disable @typescript-eslint/no-explicit-any */
/* eslint-disable jsx-a11y/alt-text */

import {
  Document,
  Image,
  Page,
  StyleSheet,
  Text,
  View,
  Font,
} from "@react-pdf/renderer";

import { BASE_URL } from "../../../lib/axiosClient";
import { baseFont, commonStyles } from "./PDFStyles";

// Register Helvetica Light
Font.register({
  family: "Helvetica-Light",
  src: "/fonts/Helvetica-Light.ttf",
  fontWeight: "light",
});

// Center report page dimensions in PDF points
const PAGE_WIDTH = 634;
const PAGE_HEIGHT = 358;

const styles = StyleSheet.create({
  page: {
    width: PAGE_WIDTH,
    height: PAGE_HEIGHT,
    position: "relative",
    backgroundColor: "#ffffff",
    overflow: "hidden",
  },

  backgroundImage: {
    position: "absolute",
    left: 0,
    top: 0,
    width: PAGE_WIDTH,
    height: PAGE_HEIGHT,
    objectFit: "fill",
  },

  // Text above the report number
  reportTitle: {
    position: "absolute",
    left: 310,
    top: 0,
    width: 142,
    height: 10,
    textAlign: "center",
    fontFamily: baseFont,
    fontSize: 5.5,
    fontWeight: "bold",
    letterSpacing: 1.1,
    color: "#BDA36A",
    transform: scaleY(1.5),
  },

  // Text below the report number
  reportVerification: {
    position: "absolute",
    left: 310,
    top: 30,
    width: 142,
    height: 10,
    textAlign: "center",
    fontFamily: baseFont,
    fontSize: 6.2,
    letterSpacing: 0.25,
    color: "#BDA36A",
    transform: scaleY(1),
  },


  // Header
  reportNumber: {
    position: "absolute",
    left: 311,
    top: 11,
    width: 142,
    height: 15,
    textAlign: "center",
    fontFamily: baseFont,
    fontSize: 11,
    letterSpacing: 0.8,
    color: "#333333",
  },

  // Left-side details
  leftDetails: {
    position: "absolute",
    left: 0,
    top: 64,
    width: 225,
    height: 196,
    overflow: "hidden",
  },

  date: {
    fontFamily: baseFont,
    fontSize: 8,
    color: "#333333",
    marginBottom: 5.5,
  },

  leftRow: {
    position: "absolute",
    left: 0,
    width: 224,
    height: 11,
    flexDirection: "row",
    alignItems: "center",
  },

  leftLabel: {
    fontFamily: baseFont,
    fontSize: 8.1,
    color: "#333333",
  },

  leftSeparator: {
    flexGrow: 1,
    height: 6,
    borderBottom: "1px dotted #686869",
    top: -1,
    marginHorizontal: 2,
  },

  leftValue: {
    maxWidth: 100,
    fontFamily: baseFont,
    fontSize: 8.1,
    color: "#4B4B4D",
    fontWeight: "bold",
    textAlign: "right",
  },

  // Center graphics
  proportionsImage: {
    position: "absolute",
    left: 257,
    top: 62,
    width: 125,
    height: 83,
    objectFit: "contain",
  },

  centerBarcode: {
    position: "absolute",
    left: 266,
    top: 348,
    width: 91,
    height: 9,
    objectFit: "contain",
  },

  centerBarcodeNumber: {
    position: "absolute",
    left: 364,
    top: 348,
    width: 62,
    fontFamily: "OCR",
    fontSize: 8,
    color: "#222222",
    letterSpacing: 0.1,
  },

  doss: {
    position: "absolute",
    left: 388,
    top: 323,
    width: 15,
    height: 22,
    fontFamily: "OCR",
    fontSize: 7.19,
    textAlign: "right",
    transform: "rotate(-90deg)",
    color: "#222222",
  },

  qrCode: {
    position: "absolute",
    left: 443,
    top: 285,
    width: 59,
    height: 59,
    objectFit: "contain",
  },

  qrCodeNumber: {
    position: "absolute",
    left: 439,
    top: 342,
    width: 65,
    textAlign: "center",
    fontFamily: "OCR",
    fontSize: 5.5,
    color: "#222222",
  },

  // Right-side details
  rightDetails: {
    position: "absolute",
    left: 532,
    top: 34,
    width: 102,
    height: 322,
    overflow: "hidden",
    paddingRight: 4,
    fontSize: 6,
  },
  address: {
    fontFamily: baseFont,
    fontWeight: "normal",
    fontSize: 6,
    color: "#333333",
    letterSpacing: 0.3,
    marginBottom: -1,
  },

  country: {
    fontFamily: baseFont,
    fontWeight: "normal",
    fontSize: 6,
    letterSpacing: 0.3,
    color: "#333333",
    bottom: -2,
  },
  barcode12Wrapper: {
    alignItems: "center",
  },

  barcode12Image: {
    width: 100,
    height: 33.5,
    right: 2,
    top: -8,
    objectFit: "contain",
  },

  barcodeNumber: {
    fontFamily: baseFont,
    fontSize: 8,
    right: 22,
    top: -17,
    letterSpacing: 0.1,
  },

  fieldLabel: {
    fontFamily: baseFont,
    fontWeight: "normal",
    fontSize: 6.5,
    right: 1,
    color: "#333",
    letterSpacing: "-0.20",
  },

  // Compact rows and text
  label: {
    fontFamily: baseFont,
    fontSize: 6,
    color: "#222222",
  },

  value: {
    fontFamily: baseFont,
    fontSize: 6,
    fontWeight: "bold",
    color: "#4B4B4D",
  },

  separator: {
    flexGrow: 1,
    borderBottom: "1px dotted #686869",
    top: -1,
    marginHorizontal: 3,
  },

  separatorInvisible: {
    flexGrow: 1,
    marginHorizontal: 1,
  },

  diagram: {
    width: 87,
    height: 68,
    marginVertical: 1.5,
    objectFit: "contain",
    bottom: 8,
    left: 2,
  },

  // Bottom barcode
  barcode10Row: {
    marginTop: 18,
  },

  barcode10Image: {
    width: 90,
    height: 10,
    objectFit: "contain",
  },

  barcode10Text: {
    fontFamily: "OCR",
    fontSize: 8,
    marginLeft: 3,
  },
});

// Convert API-relative paths to absolute image URLs.
// Absolute URLs, data URLs, and blob URLs remain unchanged.
function getImageSource(path?: string | null): string | undefined {
  if (!path) return undefined;

  if (/^(https?:|data:|blob:)/i.test(path)) {
    return path;
  }

  return `${BASE_URL}${path}`;
}

function displayValue(value: unknown): string {
  if (value === undefined || value === null) {
    return "";
  }

  return String(value).trim();
}

// Left-side report row
function MainRow({
  top,
  label,
  value,
}: {
  top: number;
  label: string;
  value?: unknown;
}) {
  const text = displayValue(value);

  if (!text) return null;

  return (
    <View style={[styles.leftRow, { top }]}>
      <Text style={styles.leftLabel}>{label}</Text>
      <View style={styles.leftSeparator} />
      <Text style={styles.leftValue}>{text}</Text>
    </View>
  );
}

// Split text into two lines without breaking words
function splitByWords(value = "", limit = 26) {
  const words = value.trim().split(/\s+/);
  const first: string[] = [];
  const rest: string[] = [];

  let length = 0;

  for (const word of words) {
    const addition = (first.length ? 1 : 0) + word.length;

    if (length + addition <= limit) {
      first.push(word);
      length += addition;
    } else {
      rest.push(word);
    }
  }

  return {
    firstLine: first.join(" "),
    remaining: rest.join(" "),
  };
}

// Compact right-side detail row
function MiniRow({
  label,
  value,
  limit = 26,
  style,
}: {
  label: string;
  value?: unknown;
  limit?: number;
  style?: any;
}) {
  const text = displayValue(value);

  if (!text) return null;

  const { firstLine, remaining } = splitByWords(text, limit);
  const hideSeparator = label === "Clarity Char:";

  return (
    <View style={style}>
      <View style={{ flexDirection: "row", width: "100%" }}>
        <Text style={styles.label}>{label}</Text>

        {!hideSeparator && <View style={styles.separator} />}

        <Text style={styles.value}>{firstLine}</Text>
      </View>

      {remaining && (
        <View style={{ flexDirection: "row", width: "100%" }}>
          <Text style={styles.label} />

          {!hideSeparator && (
            <View style={styles.separatorInvisible} />
          )}

          <Text style={styles.value}>{remaining}</Text>
        </View>
      )}
    </View>
  );
}

export default function CenterReportPDF({
  imageSrc,
  opacity = 1,
  report,
}: {
  imageSrc: string;
  opacity?: number;
  report: any;
}) {
  const gia = report?.GIANATURALDIAMONDGRADINGREPORT || {};
  const grading = report?.GRADINGRESULTS || {};
  const additional = report?.ADDITIONALGRADINGINFORMATION || {};
  const images = report?.Images || {};

  const proportionsSource = getImageSource(images.Proportions);
  const barcode10Source = getImageSource(images.Barcode10?.image);
  const barcode12Source = getImageSource(images.Barcode12?.image);
  const qrSource = getImageSource(images.QRCode);

  const reportDate = displayValue(report?.ReportDate);
  const reportNumber = displayValue(gia.GIAReportNumber);

  const jobNumber = Math.floor(10000000 + Math.random() * 90000000);
  const rawCode = Math.floor(Math.random() * 30) + 1;
  const orCode = String(rawCode).padStart(2, "0");

  const cityState = [report?.city, report?.state]
    .filter(Boolean)
    .join(", ");

  const clarityCharacteristics = displayValue(
    additional.ClarityCharacteristics
  );

  const clarityLines = splitByWords(clarityCharacteristics, 24);

  return (
    <Document>
      <Page
        size={[PAGE_WIDTH, PAGE_HEIGHT]}
        style={[styles.page, { opacity }]}
      >
        {/* Background template */}
        {imageSrc ? (
          <Image src={imageSrc} style={styles.backgroundImage} />
        ) : null}

        {/* Center report number */}
        {/* GIA report heading */}
        <Text style={styles.reportTitle}>
          GIA REPORT
        </Text>

        {/* Center report number */}
        {reportNumber ? (
          <Text style={styles.reportNumber}>
            {reportNumber}
          </Text>
        ) : null}

        {/* GIA verification text */}
        <Text style={styles.reportVerification}>
          Verify this report at gia.edu
        </Text>

        {/* Left-side report details */}
        <View style={styles.leftDetails}>
          {reportDate ? (
            <Text style={styles.date}>{reportDate}</Text>
          ) : null}

          <MainRow
            top={11}
            label="GIA Report Number"
            value={gia.GIAReportNumber}
          />

          <MainRow
            top={22}
            label="Shape and Cutting Style"
            value={gia.ShapeandCuttingStyle}
          />

          <MainRow
            top={34}
            label="Measurements"
            value={gia.Measurements}
          />

          <MainRow
            top={71}
            label="Carat Weight"
            value={grading.CaratWeight}
          />

          <MainRow
            top={82}
            label="Color Grade"
            value={grading.ColorGrade}
          />

          <MainRow
            top={93}
            label="Clarity Grade"
            value={grading.ClarityGrade}
          />

          <MainRow
            top={105}
            label="Cut Grade"
            value={grading.CutGrade}
          />

          <MainRow
            top={139}
            label="Polish"
            value={additional.Polish}
          />

          <MainRow
            top={150}
            label="Symmetry"
            value={additional.Symmetry}
          />

          <MainRow
            top={161}
            label="Fluorescence"
            value={additional.Fluorescence}
          />

          <MainRow
            top={172}
            label="Clarity Characteristics"
            value={additional.ClarityCharacteristics}
          />

          {/* Inscription */}
          <View
            style={[
              commonStyles.fieldRow,
              {
                marginBottom: 2.5,
                top: 167,
              },
            ]}
          >
            <Text
              style={[
                commonStyles.fieldLabel,
                { marginRight: -1 },
              ]}
            >
              Inscription
              <Text
                style={{
                  fontFamily: "Helvetica-Light",
                  fontSize: 7,
                  color: "#4B4B4D",
                }}
              >
                (
              </Text>

              <Text
                style={{
                  fontFamily: "DINPro",
                  fontSize: 7,
                  color: "#4B4B4D",
                }}
              >
                s
              </Text>

              <Text
                style={{
                  fontFamily: "Helvetica-Light",
                  fontSize: 7,
                  color: "#4B4B4D",
                }}
              >
                )
              </Text>
              : {"\u00A0"}
            </Text>

            <Text style={commonStyles.fieldLabel}>
              GIA {gia.GIAReportNumber}
            </Text>
          </View>
        </View>

        {/* Center proportions diagram */}
        {proportionsSource ? (
          <Image
            src={proportionsSource}
            style={styles.proportionsImage}
          />
        ) : null}

        {/* Center barcode */}
        {barcode10Source ? (
          <Image
            src={barcode10Source}
            style={styles.centerBarcode}
          />
        ) : null}

        {images.Barcode10?.number ? (
          <Text style={styles.centerBarcodeNumber}>
            {images.Barcode10.number}
          </Text>
        ) : null}

        {/* DOSS mark */}
        <Text style={styles.doss}>DOSS</Text>

        {/* QR code */}
        {qrSource ? (
          <Image src={qrSource} style={styles.qrCode} />
        ) : null}

        {images.QRcodenumber ? (
          <Text style={styles.qrCodeNumber}>
            {images.QRcodenumber}
          </Text>
        ) : null}









        {/* Right-side details */}
        <View style={styles.rightDetails}>
          {/* Address */}
          {cityState ? (
            <Text style={styles.address}>
              {cityState}
            </Text>
          ) : null}

          {report?.country ? (
            <Text style={styles.country}>
              {report.country}
            </Text>
          ) : null}

          {/* Barcode 12 */}
          {barcode12Source ? (
            <View style={styles.barcode12Wrapper}>
              <Image
                src={barcode12Source}
                style={styles.barcode12Image}
              />

              {images.Barcode12?.number ? (
                <Text style={styles.barcodeNumber}>
                  {images.Barcode12.number}
                </Text>
              ) : null}
            </View>
          ) : null}

          {/* Job number */}
          <View
            style={{
              flexDirection: "row",
              alignItems: "baseline",
              width: "100%",
              bottom: 17,
              left: 2,
            }}
          >
            <Text style={styles.fieldLabel}>JOB:</Text>

            <Text
              style={[
                styles.fieldLabel,
                { marginRight: "auto" },
              ]}
            >
              {jobNumber}
            </Text>

            <Text style={styles.fieldLabel}>{orCode}</Text>
          </View>

          {/* Report date */}
          {reportDate ? (
            <Text
              style={{
                fontFamily: baseFont,
                fontSize: 6.5,
                color: "#333333",
                letterSpacing: -0.2,
                bottom: 14,
              }}
            >
              {reportDate}
            </Text>
          ) : null}

          {/* Basic details */}
          <MiniRow

            label="GIA Report No"
            value={gia.GIAReportNumber}
            style={{ bottom: 13 }}
          />

          <MiniRow
            label="Shape"
            value={gia.ShapeandCuttingStyle}
            limit={22}
            style={{ bottom: 12 }}
          />

          <MiniRow
            label="Meas"
            value={gia.Measurements}
            style={{ bottom: 11 }}
          />

          <MiniRow
            label="Carat Weight"
            value={grading.CaratWeight}
            // style={{ top: 1 }}
            style={{ bottom: 10 }}
          />

          <MiniRow
            label="Color"
            value={grading.ColorGrade}
            // style={{ top: 1 }}
            style={{ bottom: 9 }}
          />

          <MiniRow
            label="Clarity"
            value={grading.ClarityGrade}
            style={{ bottom: 8 }}
          />

          {grading.CutGrade ? (
            <MiniRow
              label="Cut"
              value={grading.CutGrade}
              style={{ bottom: 7 }}
            />
          ) : null}

          {/* Proportions */}
          {proportionsSource ? (
            <>
              <Text style={[styles.label, { bottom: 6 }]}>
                Proportion:
              </Text>

              <Image
                src={proportionsSource}
                style={styles.diagram}
              />
            </>
          ) : null}

          {/* Additional grading information */}
          <MiniRow
            label="Polish"
            value={additional.Polish}
            style={{ bottom: 12 }}
          />

          <MiniRow
            label="Symmetry"
            value={additional.Symmetry}
            style={{ bottom: 11 }}
          />

          <MiniRow
            label="Fluorescence"
            value={additional.Fluorescence}
            style={{ bottom: 10 }}
          />

          {/* Clarity characteristics */}
          {clarityCharacteristics ? (
            <>
              <View
                style={{
                  flexDirection: "row",
                  width: "100%",
                  bottom: 9,
                }}
              >
                <Text style={styles.label}>Clarity Char:</Text>

                <Text
                  style={[
                    styles.value,
                    {
                      fontWeight: "normal",
                      left: 1,
                    },
                  ]}
                >
                  {clarityLines.firstLine}
                </Text>
              </View>

              {clarityLines.remaining ? (
                <View
                  style={{
                    flexDirection: "row",
                    width: "100%",
                    bottom: 9,
                  }}
                >
                  <Text
                    style={[
                      styles.value,
                      { fontWeight: "normal" },
                    ]}
                  >
                    {clarityLines.remaining}
                  </Text>
                </View>
              ) : null}
            </>
          ) : null}

          {/* Inscription */}
          <View
            style={{
              flexDirection: "row",
              bottom: 8,
              letterSpacing: 0.2,
            }}
          >
            <Text style={styles.label}>Ins: </Text>

            <Text style={styles.label}>
              GIA {gia.GIAReportNumber}
            </Text>
          </View>

          {/* Bottom barcode */}
          {barcode10Source ? (
            <View style={styles.barcode10Row}>
              <Image
                src={barcode10Source}
                style={styles.barcode10Image}
              />

              {images.Barcode10?.number ? (
                <Text style={styles.barcode10Text}>
                  {images.Barcode10.number}
                </Text>
              ) : null}
            </View>
          ) : null}
        </View>
      </Page>
    </Document>
  );
}

function scaleY(arg0: number): string {
  return `scaleY(${arg0})`;
}
