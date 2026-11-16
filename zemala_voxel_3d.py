import json
import os

LEDGER_FILE = "clean_ledger.jsonl"
OUTPUT_HTML = "zemala_voxel_3d.html"

def generate_3d_voxel_visualization():
    entries = []
    if os.path.exists(LEDGER_FILE):
        with open(LEDGER_FILE, "r", encoding="utf-8") as f:
            for line in f:
                if line.strip():
                    entries.append(json.loads(line.strip()))

    blocks_json = json.dumps(entries)
    num_blocks = len(entries)

    html_template = """<!DOCTYPE html>
<html lang="de">
<head>
    <meta charset="UTF-8">
    <title>ZEMALA 3D Voxel Sovereign Chain</title>
    <style>
        body {
            margin: 0;
            background-color: #050505;
            color: #00ffcc;
            font-family: monospace;
            overflow: hidden;
        }
        #info {
            position: absolute;
            top: 10px;
            left: 10px;
            z-index: 100;
            background: rgba(0, 0, 0, 0.8);
            padding: 15px;
            border: 1px solid #00ffcc;
            border-radius: 6px;
            pointer-events: none;
            max-width: 350px;
        }
        h1 {
            margin: 0 0 5px 0;
            font-size: 18px;
            color: #58a6ff;
        }
        .sub {
            font-size: 12px;
            color: #8b949e;
        }
        #canvas-container {
            width: 100vw;
            height: 100vh;
        }
    </style>
    <!-- Three.js CDN -->
    <script src="https://cdnjs.cloudflare.com/ajax/libs/three.js/r128/three.min.js"></script>
</head>
<body>
    <div id="info">
        <h1>ZEMALA 3D Voxel Matrix</h1>
        <div class="sub">Spatial Ledger Chain (NUM_BLOCKS Blocks)</div>
        <div id="details" style="margin-top: 10px; font-size: 11px; color: #7ee787;">Hover over a voxel block...</div>
    </div>
    <div id="canvas-container"></div>

    <script>
        const ledgerData = BLOCK_DATA_JSON;

        // Scene Setup
        const scene = new THREE.Scene();
        scene.background = new THREE.Color(0x050505);
        scene.fog = new THREE.FogExp2(0x050505, 0.05);

        const camera = new THREE.PerspectiveCamera(60, window.innerWidth / window.innerHeight, 0.1, 1000);
        camera.position.set(0, 5, 15);

        const renderer = new THREE.WebGLRenderer({ antialias: true });
        renderer.setSize(window.innerWidth, window.innerHeight);
        document.getElementById('canvas-container').appendChild(renderer.domElement);

        // Lighting
        const ambientLight = new THREE.AmbientLight(0xffffff, 0.6);
        scene.add(ambientLight);

        const pointLight = new THREE.PointLight(0x58a6ff, 1.5, 50);
        pointLight.position.set(0, 10, 10);
        scene.add(pointLight);

        // Voxel Blocks Generation
        const blocks = [];
        const group = new THREE.Group();
        scene.add(group);

        const boxGeo = new THREE.BoxGeometry(1.8, 1.8, 1.8);
        const wireGeo = new THREE.EdgesGeometry(boxGeo);

        ledgerData.forEach((block, index) => {
            const x = (index - ledgerData.length / 2) * 3.0;
            const y = Math.sin(index * 0.5) * 2.0;
            const z = 0;

            const color = index === 0 ? 0xff7b72 : (index % 2 === 0 ? 0x58a6ff : 0x7ee787);
            const material = new THREE.MeshPhongMaterial({
                color: color,
                emissive: color,
                emissiveIntensity: 0.2,
                transparent: true,
                opacity: 0.9,
                shininess: 100
            });

            const cube = new THREE.Mesh(boxGeo, material);
            cube.position.set(x, y, z);

            const wireMat = new THREE.LineBasicMaterial({ color: 0xffffff, linewidth: 2 });
            const wireframe = new THREE.LineSegments(wireGeo, wireMat);
            cube.add(wireframe);

            cube.userData = { block: block, index: index };
            group.add(cube);
            blocks.push(cube);

            if (index > 0) {
                const prevX = (index - 1 - ledgerData.length / 2) * 3.0;
                const prevY = Math.sin((index - 1) * 0.5) * 2.0;
                const points = [
                    new THREE.Vector3(prevX, prevY, 0),
                    new THREE.Vector3(x, y, z)
                ];
                const lineGeo = new THREE.BufferGeometry().setFromPoints(points);
                const lineMat = new THREE.LineBasicMaterial({ color: 0x30363d, linewidth: 2 });
                const line = new THREE.Line(lineGeo, lineMat);
                group.add(line);
            }
        });

        // Raycasting for Interaction
        const raycaster = new THREE.Raycaster();
        const mouse = new THREE.Vector2();
        const detailsEl = document.getElementById('details');

        window.addEventListener('mousemove', (event) => {
            mouse.x = (event.clientX / window.innerWidth) * 2 - 1;
            mouse.y = -(event.clientY / window.innerHeight) * 2 + 1;

            raycaster.setFromCamera(mouse, camera);
            const intersects = raycaster.intersectObjects(blocks);

            if (intersects.length > 0) {
                const d = intersects[0].object.userData;
                const actionStr = d.block.payload.action || d.block.payload.event || 'GENESIS';
                detailsEl.innerHTML = "<strong>BLOCK #" + d.block.index + "</strong><br>" +
                                      "Time: " + d.block.timestamp + "<br>" +
                                      "Hash: " + d.block.hash.substring(0, 16) + "...<br>" +
                                      "Action: " + actionStr;
                intersects[0].object.scale.set(1.2, 1.2, 1.2);
            } else {
                blocks.forEach(b => b.scale.set(1, 1, 1));
            }
        });

        window.addEventListener('resize', () => {
            camera.aspect = window.innerWidth / window.innerHeight;
            camera.updateProjectionMatrix();
            renderer.setSize(window.innerWidth, window.innerHeight);
        });

        let angle = 0;
        function animate() {
            requestAnimationFrame(animate);
            angle += 0.005;
            group.rotation.y = angle * 0.5;
            renderer.render(scene, camera);
        }
        animate();
    </script>
</body>
</html>
"""

    html_content = html_template.replace("NUM_BLOCKS", str(num_blocks)).replace("BLOCK_DATA_JSON", blocks_json)

    with open(OUTPUT_HTML, "w", encoding="utf-8") as f:
        f.write(html_content)
    print(f"3D Voxel WebGL visualization generated successfully: {OUTPUT_HTML}")

if __name__ == "__main__":
    generate_3d_voxel_visualization()
