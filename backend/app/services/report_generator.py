from io import BytesIO
from reportlab.lib import colors
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, PageBreak

def generate_report(data: dict) -> bytes:
    output = BytesIO()
    doc = SimpleDocTemplate(output, pagesize=letter, rightMargin=44, leftMargin=44, topMargin=42, bottomMargin=42)
    styles = getSampleStyleSheet()
    story = [Paragraph("AI VisionGuard", styles["Title"]), Paragraph("Object detection & robustness report", styles["Heading2"]), Spacer(1, 10)]
    story.append(Paragraph(f"Analysis ID: {data['analysis_id']}<br/>Date: {data['created_at']}<br/>Model: {data['model']}<br/>Confidence threshold: {data['confidence_threshold']:.0%}<br/>Mode: {data['analysis_mode']}", styles["BodyText"]))
    for result in data["results"]:
        story += [Spacer(1, 12), Paragraph(result["image_name"], styles["Heading2"]), Paragraph(f"Detected objects: {len(result['detected_objects'])}", styles["BodyText"])]
        rows = [["Class", "Confidence", "Bounding box (x1, y1, x2, y2)"]]
        rows += [[o["label"], f"{o['confidence']:.1%}", ", ".join(map(str, o["bbox"]))] for o in result["detected_objects"]]
        if len(rows) == 1: rows.append(["No detections above threshold", "—", "—"])
        table = Table(rows, colWidths=[130, 90, 265], repeatRows=1)
        table.setStyle(TableStyle([("BACKGROUND", (0,0),(-1,0), colors.HexColor("#172d43")), ("TEXTCOLOR",(0,0),(-1,0),colors.white), ("GRID",(0,0),(-1,-1),0.4,colors.HexColor("#cad5e1")), ("ROWBACKGROUNDS",(0,1),(-1,-1),[colors.white,colors.HexColor("#f2f6fa")]), ("FONTSIZE",(0,0),(-1,-1),8), ("VALIGN",(0,0),(-1,-1),"MIDDLE")]))
        story += [Spacer(1, 6), table]
        for comp in result.get("robustness", []):
            m = comp["metrics"]
            story += [Spacer(1, 9), Paragraph(f"{comp['transformation'].title()} — {m['detection_consistency']:.1f}% consistency; {m['matched_count']} matched, {m['lost_count']} lost, {m['new_count']} new; robustness score {m['robustness_score']:.1f}", styles["BodyText"])]
    story += [Spacer(1, 18), Paragraph("Methodology", styles["Heading2"]), Paragraph("Detections are predictions above the selected confidence threshold; confidence is not accuracy. Matching uses greedy highest-IoU one-to-one pairing with class-label consistency and IoU >= 0.50. Detection consistency = matched detections / original detections × 100. With zero original detections, consistency is 100% only when transformed also yields zero detections, otherwise 0%. Robustness score equals detection consistency. This score reflects only the selected digital transformations and has no ground-truth validation. ShapeShifter physical attacks are not integrated.", styles["BodyText"])]
    doc.build(story)
    return output.getvalue()

