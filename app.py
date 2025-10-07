from flask import Flask, render_template, request, jsonify
import networkx as nx
import osmnx as ox
import folium

app = Flask(__name__)

# 🧠 Simple chatbot responses
def chatbot_reply(message):
    message = message.lower()
    if "hello" in message or "hi" in message:
        return "Hello! How can I assist you with your route today?"
    elif "help" in message:
        return "You can ask about route finding, shortest paths, or technologies used."
    elif "tech" in message or "technology" in message:
        return "We use Python, Flask, NetworkX, OSMnx, and Folium for visualization."
    elif "team" in message:
        return "We are The Path Seekers: Mohit, Gaurav, Madhav, and Piyush."
    else:
        return "I'm still learning! Try asking about the shortest path or our tech stack."

# 🌐 Homepage
@app.route('/')
def index():
    return render_template('index.html')

# 💬 Chatbot endpoint
@app.route('/chat', methods=['POST'])
def chat():
    user_message = request.json.get('message', '')
    response = chatbot_reply(user_message)
    return jsonify({'reply': response})

# 📍 Route finder processing (Dijkstra + Folium)
@app.route('/map', methods=['POST'])
def map_view():
    source = request.form['source']
    destination = request.form['destination']

    try:
        # Load driving graph for India
        graph = ox.graph_from_place("India", network_type='drive')

        # Geocode locations
        src_point = ox.geocode(source)
        dst_point = ox.geocode(destination)

        # Get nearest nodes
        src_node = ox.distance.nearest_nodes(graph, src_point[1], src_point[0])
        dst_node = ox.distance.nearest_nodes(graph, dst_point[1], dst_point[0])

        # Find shortest path using Dijkstra
        path = nx.shortest_path(graph, src_node, dst_node, weight='length')

        # Generate coordinates for path
        path_coords = [(graph.nodes[n]['y'], graph.nodes[n]['x']) for n in path]

        # Center map on midpoint
        midpoint = ((src_point[0] + dst_point[0]) / 2, (src_point[1] + dst_point[1]) / 2)
        m = folium.Map(location=midpoint, zoom_start=12)

        # Draw route
        folium.PolyLine(path_coords, color='blue', weight=5, opacity=0.8).add_to(m)

        # Add markers
        folium.Marker(path_coords[0], popup="Source", icon=folium.Icon(color='green')).add_to(m)
        folium.Marker(path_coords[-1], popup="Destination", icon=folium.Icon(color='red')).add_to(m)

        # Render inline map
        map_html = m._repr_html_()

        return render_template('map.html', map_html=map_html, source=source, destination=destination)

    except Exception as e:
        return f"<h2>Error: {e}</h2><p>Ensure both locations are valid and within India.</p>"

# 📌 Static combined route map
@app.route('/combined')
def combined_map():
    return render_template('combined.html')

# 🔁 Static alternative routes (dynamically loaded if exist)
@app.route('/alternative')
def alternative_routes():
    return render_template('alternative.html')

# 🚩 Static shortest route map
@app.route('/shortest')
def shortest_route_static():
    return render_template('outputmap.html')

# 🚀 Flask runner
if __name__ == '__main__':
    app.run(debug=True)
