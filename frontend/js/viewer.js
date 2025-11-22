// Configuración de la Escena 3D
let scene, camera, renderer, controls;
const containerEl = document.getElementById('viewer3D');

// Mapa de colores para diferenciar productos
const COLORS = {
    'Caja Grande Textil': 0x3b82f6,      // Azul
    'Caja Pequeña Electrónica': 0xef4444, // Rojo
    'DEFAULT': 0x10b981                   // Verde
};

// 1. Inicializar el entorno 3D (Luces, Cámara, Acción)
function init3D() {
    // Limpiar si ya había algo
    containerEl.innerHTML = '';

    // Escena
    scene = new THREE.Scene();
    scene.background = new THREE.Color(0xf3f4f6); // Gris clarito

    // Cámara (Perspectiva)
    const width = containerEl.clientWidth;
    const height = containerEl.clientHeight;
    camera = new THREE.PerspectiveCamera(50, width / height, 0.1, 100);
    camera.position.set(8, 6, 8); // Nos paramos en diagonal
    camera.lookAt(0, 1, 0);

    // Renderizador
    renderer = new THREE.WebGLRenderer({ antialias: true });
    renderer.setSize(width, height);
    renderer.shadowMap.enabled = true;
    containerEl.appendChild(renderer.domElement);

    // Controles (Para rotar con el mouse)
    controls = new THREE.OrbitControls(camera, renderer.domElement);
    controls.enableDamping = true;

    // Luces
    const ambientLight = new THREE.AmbientLight(0xffffff, 0.6);
    scene.add(ambientLight);

    const dirLight = new THREE.DirectionalLight(0xffffff, 0.8);
    dirLight.position.set(10, 20, 10);
    dirLight.castShadow = true;
    scene.add(dirLight);

    // Piso (Grid)
    const gridHelper = new THREE.GridHelper(20, 20);
    scene.add(gridHelper);

    // Dibujar el Marco del Contenedor (Referencia visual)
    drawContainerFrame();

    // Iniciar Loop de animación
    animate();
}

// Dibujar el esqueleto del contenedor (20 pies estándar)
function drawContainerFrame() {
    // Dimensiones aprox: 6m largo, 2.4m alto, 2.4m ancho
    const geometry = new THREE.BoxGeometry(5.9, 2.39, 2.35);
    const edges = new THREE.EdgesGeometry(geometry);
    const line = new THREE.LineSegments(edges, new THREE.LineBasicMaterial({ color: 0x000000 }));
    
    // Ajustamos posición: Three.js centra el objeto, así que lo subimos la mitad de su altura
    // para que quede sobre el piso.
    line.position.set(5.9 / 2, 2.39 / 2, 2.35 / 2);
    scene.add(line);
}

// Loop de animación (60 FPS)
function animate() {
    requestAnimationFrame(animate);
    controls.update();
    renderer.render(scene, camera);
}

// ==========================================
// LÓGICA DE CONEXIÓN CON PYTHON
// ==========================================

document.getElementById('btnOptimizar').addEventListener('click', async () => {
    const btn = document.getElementById('btnOptimizar');
    const originalText = btn.innerText;
    btn.innerText = "⏳ Calculando...";
    btn.disabled = true;

    try {
        // 1. Llamar a la API
        const response = await fetch('http://127.0.0.1:8000/optimizar/ORD-2025-001', {
            method: 'POST'
        });

        if (!response.ok) throw new Error("Error en el servidor");

        const data = await response.json();
        
        // Tomamos el primer contenedor (para simplificar)
        const containerData = data[0]; 

        // 2. Inicializar escena limpia
        init3D();

        // 3. Dibujar cada caja
        containerData.items.forEach(item => {
            drawBox(item);
        });

        // 4. Actualizar Estadísticas
        document.getElementById('statsCard').style.display = 'block';
        document.getElementById('statCount').innerText = containerData.items.length;
        document.getElementById('statVol').innerText = containerData.porcentaje_uso + "%";

    } catch (error) {
        console.error(error);
        alert("Error conectando con el Backend. ¿Está prendido uvicorn?");
    } finally {
        btn.innerText = originalText;
        btn.disabled = false;
    }
});

function drawBox(item) {
    // Geometría de la caja
    const geometry = new THREE.BoxGeometry(item.largo, item.alto, item.ancho); // OJO: Mapeo de ejes
    
    const color = COLORS[item.nombre] || COLORS['DEFAULT'];
    const material = new THREE.MeshStandardMaterial({ color: color, roughness: 0.5 });
    
    const cube = new THREE.Mesh(geometry, material);

    // --- MAGIA MATEMÁTICA ---
    // Tu algoritmo devuelve la esquina inferior (x, y, z).
    // Three.js dibuja desde el CENTRO del cubo.
    // Fórmula: Centro = Esquina + (Dimensión / 2)
    
    // Mapeo de Coordenadas:
    // Python X (Largo) -> Three.js X
    // Python Z (Alto)  -> Three.js Y (En 3D web, Y suele ser "arriba")
    // Python Y (Ancho) -> Three.js Z (Profundidad)

    cube.position.x = item.x + (item.largo / 2);
    cube.position.y = item.z + (item.alto / 2);  // Z de Python pasa a ser Y aquí
    cube.position.z = item.y + (item.ancho / 2); // Y de Python pasa a ser Z aquí

    // Bordes negros para que se vea mejor
    const edges = new THREE.EdgesGeometry(geometry);
    const line = new THREE.LineSegments(edges, new THREE.LineBasicMaterial({ color: 0x000000 }));
    cube.add(line);

    scene.add(cube);
}

// Manejar redimensionamiento de ventana
window.addEventListener('resize', () => {
    if (!camera || !renderer) return;
    camera.aspect = containerEl.clientWidth / containerEl.clientHeight;
    camera.updateProjectionMatrix();
    renderer.setSize(containerEl.clientWidth, containerEl.clientHeight);
});

// Iniciar escena vacía al cargar
init3D();