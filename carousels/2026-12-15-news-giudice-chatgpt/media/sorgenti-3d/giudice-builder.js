  giudice() {
    // "ChatGPT giudice": il simbolo di ChatGPT (path da Wikimedia Commons, "ChatGPT logo.svg", pubblico dominio)
    // estruso in cromo, con il tocco nero dei magistrati, la toga nera e il martelletto (cromo + vetro blu).
    const KNOT = 'M1107.3 299.1c-197.999 0-373.9 127.3-435.2 315.3L650 743.5v427.9c0 21.4 11 40.4 29.4 51.4l344.5 198.515V833.3h.1v-27.9L1372.7 604c33.715-19.52 70.44-32.857 108.47-39.828L1447.6 450.3C1361 353.5 1237.1 298.5 1107.3 299.1zm0 117.5-.6.6c79.699 0 156.3 27.5 217.6 78.4-2.5 1.2-7.4 4.3-11 6.1L952.8 709.3c-18.4 10.4-29.4 30-29.4 51.4V1248l-155.1-89.4V755.8c-.1-187.099 151.601-338.9 339-339.2z';
    const shapes = SVGLoader.createShapes(new SVGLoader().parse(`<svg xmlns="http://www.w3.org/2000/svg"><path d="${KNOT}"/></svg>`).paths[0]);
    const base = new THREE.ExtrudeGeometry(shapes, { depth: 150, bevelEnabled: true, bevelThickness: 40, bevelSize: 22, bevelSegments: 10, curveSegments: 32 });
    base.translate(-1203, -1203, -75); base.rotateX(Math.PI); base.scale(1 / 1000, 1 / 1000, 1 / 1000);
    const black = new THREE.MeshPhysicalMaterial({ color: 0x15161c, roughness: 0.32, metalness: 0, clearcoat: 1, clearcoatRoughness: 0.12, sheen: 1, sheenColor: new THREE.Color(0x8595FF), sheenRoughness: 0.5 });
    const P = +(q.get('pose') || 0);
    const who = new THREE.Group();
    const head = new THREE.Group();
    for (let k = 0; k < 6; k++) { const m = new THREE.Mesh(base, chrome); m.rotation.z = k * Math.PI / 3; head.add(m); }
    // disco di vetro dietro il simbolo, come una moneta: dà corpo e fa leggere il cromo
    const disc = new THREE.Mesh(new THREE.CylinderGeometry(1.08, 1.08, 0.12, 128), glass); disc.rotation.x = Math.PI / 2; disc.position.z = -0.14; head.add(disc);
    const rim = new THREE.Mesh(new THREE.TorusGeometry(1.08, 0.05, 32, 200), chrome); rim.position.z = -0.14; head.add(rim);
    who.add(head);
    // tocco: cilindro nero appena svasato, con due galloni di cromo
    const hat = new THREE.Group();
    const hatPts = [[0.001, 0], [0.70, 0], [0.74, 0.04], [0.80, 0.60], [0.80, 0.64], [0.001, 0.64]].map(([x, y]) => new THREE.Vector2(x, y));
    hat.add(new THREE.Mesh(new THREE.LatheGeometry(hatPts, 128), black));
    for (const [y, r] of [[0.08, 0.715], [0.52, 0.79]]) { const b = new THREE.Mesh(new THREE.TorusGeometry(r, 0.035, 24, 160), chrome); b.rotation.x = Math.PI / 2; b.position.y = y; hat.add(b); }
    const topRim = new THREE.Mesh(new THREE.TorusGeometry(0.78, 0.03, 24, 160), chrome); topRim.rotation.x = Math.PI / 2; topRim.position.y = 0.63; hat.add(topRim);
    hat.position.set(0.05, 0.98, -0.1); hat.rotation.set(0.28, 0, -0.12);
    who.add(hat);
    // toga: spalle nere a campana, colletto di cromo
    const togaPts = [[0.001, -1.05], [0.42, -1.05], [0.55, -1.12], [1.15, -1.40], [1.55, -1.80], [1.75, -2.40], [1.80, -2.75], [0.001, -2.75]].map(([x, y]) => new THREE.Vector2(x, y));
    const toga = new THREE.Mesh(new THREE.LatheGeometry(new THREE.SplineCurve(togaPts.slice(1, -1)).getPoints(80).concat([togaPts[7]]).reverse().concat([]).reverse(), 160), black);
    toga.scale.z = 0.55; toga.position.z = -0.35; who.add(toga);
    const collar = new THREE.Mesh(new THREE.TorusGeometry(0.5, 0.06, 32, 160), chrome); collar.rotation.x = Math.PI / 2; collar.position.set(0, -1.07, -0.35); collar.scale.y = 0.55; who.add(collar);
    // cordoni di cromo sul petto (come sulle toghe dei magistrati)
    for (const s of [-1, 1]) {
      const c = new THREE.CatmullRomCurve3([new THREE.Vector3(0.55 * s, -1.15, 0.0), new THREE.Vector3(0.75 * s, -1.6, 0.35), new THREE.Vector3(0.62 * s, -2.1, 0.55)]);
      who.add(new THREE.Mesh(new THREE.TubeGeometry(c, 80, 0.04, 16, false), chrome));
    }
    scene.add(who);
    // martelletto: testa di cromo con fasce di vetro blu, manico di vetro blu, base di cromo
    const gavel = new THREE.Group();
    const hd = new THREE.Mesh(new THREE.CylinderGeometry(0.26, 0.26, 0.95, 96), chrome); hd.rotation.z = Math.PI / 2; gavel.add(hd);
    for (const x of [-0.3, 0.3]) { const band = new THREE.Mesh(new THREE.CylinderGeometry(0.275, 0.275, 0.09, 96), blueGlass); band.rotation.z = Math.PI / 2; band.position.x = x; gavel.add(band); }
    for (const x of [-0.475, 0.475]) { const cap = new THREE.Mesh(new THREE.SphereGeometry(0.26, 64, 32), chrome); cap.scale.x = 0.18; cap.position.x = x; gavel.add(cap); }
    const handle = new THREE.Mesh(new THREE.CapsuleGeometry(0.075, 1.35, 16, 64), blueGlass); handle.position.y = -0.95; gavel.add(handle);
    gavel.position.set(1.95, -1.15, 0.9); gavel.rotation.set(0.25, -0.5, 0.75);
    scene.add(gavel);
    const block = new THREE.Mesh(new THREE.CylinderGeometry(0.62, 0.66, 0.2, 128), chrome); block.position.set(1.75, -2.45, 0.9); scene.add(block);
    camera = new THREE.PerspectiveCamera(30, 1.2, 0.1, 60);
    camera.position.set(0.3, 0.2, 10.5); camera.lookAt(0.45, -0.55, 0);
    renderer.setSize(Math.round(1080 * SS / 1.2 * 1.2), Math.round(900 * SS));
  },
