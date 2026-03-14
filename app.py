from flask import Flask, render_template, request, send_file
from calculations.absorption_solver import solve_absorption, sensitivity_analysis
from calculations.report import create_report
import plotly.graph_objs as go
import plotly
import json

app = Flask(__name__)


@app.route("/")
def home():
    return render_template("home.html")


@app.route("/theory")
def theory():
    return render_template("theory.html")


@app.route("/calculate", methods=["GET", "POST"])
def calculate():

    if request.method == "POST":

        y0 = float(request.form.get("y0", 0.06))
        G = float(request.form.get("G", 150))
        L = float(request.form.get("L", 200))
        m = float(request.form.get("m", 0.5))
        ytarget = float(request.form.get("ytarget", 0.004))

        mode = request.form.get("mode", "cross")
        show_steps = request.form.get("show_steps") == "on"

        # ---- solve absorption ----
        eq_x, eq_y, op_x, op_y, stair_x, stair_y, stages, stage_details, ratio = solve_absorption(
            y0=y0,
            G=G,
            L=L,
            m=m,
            ytarget=ytarget,
            mode=mode
        )

        # ---- McCabe-Thiele graph ----
        fig = go.Figure()

        fig.add_trace(go.Scatter(
            x=eq_x,
            y=eq_y,
            mode="lines",
            name="Equilibrium line (y = m x)",
            line=dict(color="#ff7f0e", dash="dash")
        ))

        fig.add_trace(go.Scatter(
            x=op_x,
            y=op_y,
            mode="lines",
            name=f"Operating line (L/G={ratio:.2f})",
            line=dict(color="#1f77b4")
        ))

        fig.add_trace(go.Scatter(
            x=stair_x,
            y=stair_y,
            mode="lines+markers",
            name="Stages",
            line=dict(color="#2ca02c")
        ))

        fig.update_layout(
            title="McCabe-Thiele Diagram",
            xaxis_title="X (liquid)",
            yaxis_title="Y (gas)",
            template="plotly_dark",
            hovermode="closest"
        )

        graphJSON = json.dumps(fig, cls=plotly.utils.PlotlyJSONEncoder)

        # ---- sensitivity analysis ----
        ratio_range, stage_curve = sensitivity_analysis(
            y0=y0,
            ytarget=ytarget,
            m=m,
            mode=mode
        )

        sens_fig = go.Figure()

        sens_fig.add_trace(go.Scatter(
            x=ratio_range,
            y=stage_curve,
            mode="lines+markers",
            name="Stages vs L/G"
        ))

        sens_fig.update_layout(
            title="Sensitivity analysis (L/G vs stages)",
            xaxis_title="L/G",
            yaxis_title="Stages",
            template="plotly_dark"
        )

        stage_sens_JSON = json.dumps(
            sens_fig,
            cls=plotly.utils.PlotlyJSONEncoder
        )

        table = list(zip(range(len(stair_x)), stair_x, stair_y))

        return render_template(
            "results.html",
            graphJSON=graphJSON,
            stage_sens_JSON=stage_sens_JSON,
            table=table,
            stages=stages,
            y0=y0,
            ytarget=ytarget,
            G=G,
            L=L,
            m=m,
            ratio=ratio,
            mode=mode,
            show_steps=show_steps,
            stage_details=stage_details
        )

    return render_template("calculate.html")


@app.route("/download_report")
def download_report():

    y0 = float(request.args.get("y0", 0))
    ytarget = float(request.args.get("ytarget", 0))
    G = float(request.args.get("G", 0))
    L = float(request.args.get("L", 0))
    m = float(request.args.get("m", 0))
    mode = request.args.get("mode")
    stages = int(request.args.get("stages", 0))
    ratio = float(request.args.get("ratio", 0))

    report_path = create_report(
        stages,
        y0,
        ytarget,
        G=G,
        L=L,
        m=m,
        mode=mode,
        ratio=ratio
    )

    return send_file(
        report_path,
        as_attachment=True,
        download_name="absorption_report.pdf"
    )


if __name__ == "__main__":
    app.run(debug=True)