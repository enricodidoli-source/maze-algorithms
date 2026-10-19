import base64
import io
from flask import Flask, jsonify, render_template, request
import matplotlib
import matplotlib.pyplot as plt

matplotlib.use("Agg")  

from maze import MazeGame

app = Flask(__name__)
game = None

def fig_to_base64(fig):
    buf = io.BytesIO()
    fig.savefig(buf, format="png", bbox_inches="tight")
    buf.seek(0)
    img_b64 = base64.b64encode(buf.getvalue()).decode("utf-8")
    return f"data:image/png;base64,{img_b64}"

@app.route("/")
def index():
    return render_template("index.html")

@app.route("/get_maze", methods=["GET"])
def get_maze():
    global game
    algo = request.args.get('algo', 'Recursive_Backtracking')
    size_str = request.args.get('size', '5')
    
    try:
        size = int(size_str)
    except ValueError:
        size = 5

    if game is not None and game.fig is not None:
        plt.close(game.fig)

    plot_s = max(3.5, size * 0.4)
    game = MazeGame(rows=size, cols=size, algorithm=algo, plot_size=(plot_s, plot_s))

    return jsonify({
        "image": fig_to_base64(game.fig), 
        "status": "Game ready",
        "moves": game.visited_cells,
        "corridors": game.corridors,
        "intersections": game.intersection,
        "dead_ends": game.dead_ends
    })

@app.route("/move", methods=["POST"])
def move():
    global game
    if game is None:
        return jsonify({"error": "No active game"}), 400

    data = request.get_json()
    direction = data.get("direction")

    if direction not in game.play_movements:
        return jsonify({"error": "Invalid move"}), 400

    fig = game.play_move(direction)
    is_won = game.previous_cell == game.end

    return jsonify({
        "image": fig_to_base64(fig),
        "moves": game.visited_cells,
        "corridors": game.corridors,
        "intersections": game.intersection,
        "dead_ends": game.dead_ends,
        "won": is_won
    })

if __name__ == "__main__":
    app.run(debug=True, port=5000)