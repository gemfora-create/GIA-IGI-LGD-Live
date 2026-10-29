import { View, Text, StyleSheet, Font } from "@react-pdf/renderer"
import { baseFont } from "./PDFStyles"

import InvoicePDFSectionMini1 from "./InvoicePDFSectionMini1"
import InvoicePDFSectionMini2 from "./InvoicePDFSectionMini2"
import InvoicePDFSectionMini3 from "./InvoicePDFSectionMini3"
import InvoicePDFSectionMini4 from "./InvoicePDFSectionMini4"

Font.register({
  family: "DINPro",
  fonts: [
    { src: "/fonts/DINPro-Light_13935.ttf", fontWeight: "normal" },
    { src: "/fonts/DINPro-Medium_13936.ttf", fontWeight: "bold" },
  ],
})

const styles = StyleSheet.create({
  block: {
    position: "absolute",
    left: 6,
    width: 1224,
    height: 396,
  },

  // GIA title, report number, and verification text
  titleContainer: {
    position: "absolute",
    left: 36,
    top: 0,
    width: "100%",
    height: 80,
  },

  // GIA REPORT
  reportTitle: {
    position: "absolute",
    left: 540,
    top: 25,
    width: 140,
    height: 10,
    textAlign: "center",
    fontFamily: baseFont,
    fontWeight: "bold",
    fontSize: 5.5,
    letterSpacing: 1.1,
    // color: "#BDA36A",
    color: "#d7b56d",
    transform: "scaleY(1.5)",
  },

  // GIA report number
  titleText: {
    position: "absolute",
    left: 540,
    top: 36,
    width: 142,
    height: 16,
    textAlign: "center",
    fontFamily: baseFont,
    fontSize: 11,
    letterSpacing: 0.8,
    color: "#222222",
  },

  // Verify this report at gia.edu
  reportVerification: {
    position: "absolute",
    left: 538,
    top: 53,
    width: 142,
    height: 10,
    textAlign: "center",
    fontFamily: baseFont,
    fontWeight: "bold",
    fontSize: 6.2,
    // letterSpacing: 0.25,
    // color: "#D6A153",
    color: "#d7b56d",
    transform: scaleY(1),
  },

  // giatextContainer: {
  //   width: "100%",
  //   textAlign: "center",
  //   // paddingBottom: "10px",
  //   left: 36,
  // },
  // verifytextContainer: {
  //     width: "100%",
  //     textAlign: "center",
  //     // paddingBottom: "10px",
  //     left: 36,
  //   },
  //   verifytitleText: {
  //     fontFamily: baseFont,
  //     fontSize: 7,
  //     letterSpacing: -0.60,
  //     color: "#A39150",
  //     // top: 0
  //   },

  //   giatitleText: {
  //     fontFamily: baseFont,
  //     fontSize: 7,
  //     letterSpacing: -0.80,
  //     color: "#A39150",
  //     top:24,
  //     transform: "scaleY(1.4)",
  //   },

  section1: {
    position: "absolute",
    left: 288,
    width: 208,
    height: 180,
    top: 83,
    alignContent: "center",
    overflow: "hidden",
  },

  section2: {
    position: "absolute",
    left: 491,
    top: 70,
    width: 200,
    overflow: "hidden",
  },

  section3: {
    position: "absolute",
    left: 692,
    top: 287,
    width: 80,
    overflow: "hidden",
    alignItems: "center",
    justifyContent: "flex-start",
  },

  section4: {
    position: "absolute",
    left: 790,
    top: 40,
    width: 94,
    overflow: "hidden",
  },

})

export default function MiniReportBlock({
  report,
  top,
}: {
  report: any;
  top: number;
}) {
  return (
    <View style={[styles.block, { top }]}>
      <View style={styles.titleContainer}>
        <Text style={styles.reportTitle}>
          GIA REPORT
        </Text>

        <Text style={styles.titleText}>
          {
            report.GIANATURALDIAMONDGRADINGREPORT
              ?.GIAReportNumber
          }
        </Text>

        <Text style={styles.reportVerification}>
          Verify this report at gia.edu
        </Text>
      </View>

      <View style={styles.section1}>
        <InvoicePDFSectionMini1 report={report} />
      </View>

      <View style={styles.section2}>
        <InvoicePDFSectionMini2 report={report} />
      </View>

      <View style={styles.section3}>
        <InvoicePDFSectionMini3 report={report} />
      </View>

      <View style={styles.section4}>
        <InvoicePDFSectionMini4
          report={report}
          bottomReport={top === 432}
        />
      </View>
    </View>
  );
}


function scaleY(arg0: number): string {
  return `scaleY(${arg0})`;
}