# app.py

from astro_calc import compute_full_chart, is_manglik, compute_vimshottari_mahadasha, long_to_sign
from dateutil import parser
import gradio as gr


def answer(date_str, time_str, lat, lon, question):
    dt = parser.parse(date_str + " " + time_str)
    chart = compute_full_chart(dt.year, dt.month, dt.day, dt.hour, dt.minute, dt.second, lat, lon)

    longs = chart["planet_longitudes"]
    asc = chart["ascendant"]
    moon = longs["Moon"]
    mars = longs["Mars"]

    q = question.lower()

    ## ---------- INTENT HANDLERS ----------
    if "manglik" in q:
        res = is_manglik(asc, moon, mars)
        if res["manglik_from_asc"] or res["manglik_from_moon"]:
            return (
                f"You ARE Manglik.\n\n"
                f"Mars house from Ascendant: {res['mars_house_from_asc']}\n"
                f"Mars house from Moon: {res['mars_house_from_moon']}"
            )
        else:
            return (
                f"You are NOT Manglik.\n\n"
                f"Mars house from Ascendant: {res['mars_house_from_asc']}\n"
                f"Mars house from Moon: {res['mars_house_from_moon']}"
            )

    if "moon" in q and "sign" in q:
        return f"Moon sign: {chart['moon_sign']} ({chart['moon_pos']:.2f}°)"

    if "mahadasha" in q or "dasha" in q:
        md = compute_vimshottari_mahadasha(moon, chart["jd"])
        return (
            f"Current Mahadasha: {md['current_mahadasha']}\n"
            f"Years into current: {md['years_into_current']:.2f}\n"
            f"Years remaining: {md['years_remaining']:.2f}"
        )

    ## Default – show full chart summary
    summary = "Ascendant: {:.2f}°\n".format(chart["ascendant"])
    for p, v in longs.items():
        summary += f"{p}: {v:.2f}° ({long_to_sign(v)})\n"

    return summary + "\nAsk: Am I Manglik? What is my Moon sign? etc."


def launch_app():
    with gr.Blocks() as ui:
        gr.Markdown("# 🔮 Astro Bot — Vedic Astrology Assistant")

        d = gr.Textbox(label="Birth Date (YYYY-MM-DD)")
        t = gr.Textbox(label="Birth Time (HH:MM 24h format)")
        lat = gr.Number(label="Latitude")
        lon = gr.Number(label="Longitude")
        q = gr.Textbox(label="Your Question")
        out = gr.Textbox(label="AstroBot Answer", lines=20)

        btn = gr.Button("Ask")

        btn.click(answer, [d, t, lat, lon, q], out)

    ui.launch()


if __name__ == "__main__":
    launch_app()
