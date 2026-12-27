"""
3D WebGL Perspective Viewer (Three.js)
Provides a calibrated, neutral-graphite 60 FPS 3D highway simulation with:
- Deterministic Python SafetyEngine trajectory playback & smooth 60 FPS interpolation
- Independent Left (+X) and Right (-X) Blind-Spot zone highlights
- Live distance & relative-speed sprite labels on lead and adjacent vehicles
- Distinct Planned Path vs. Vehicle Current Path trajectory overlays
- Toggleable Sensor Rays (LiDAR/Radar fan + cone) and Detection Overlays
- Roadside Barrier + Ghost Echo rendering for false-positive barrier scenario
- Chase, Top-Down, and Driver Hood camera modes with sessionStorage persistence
"""

import json
from typing import List, Dict, Any, Optional


def get_road_style(road_condition: str):
    """Returns Three.js road surface color, roughness, metalness, and badge HTML."""
    if road_condition == "Dry":
        return "0x242a35", "0.78", "0.08", '<span style="color:#22C55E; font-weight:600;">Dry (μ=0.85)</span>'
    if road_condition == "Wet":
        return "0x101622", "0.18", "0.45", '<span style="color:#22D3EE; font-weight:600;">Wet (μ=0.50)</span>'
    return "0x3b4c60", "0.22", "0.38", '<span style="color:#A78BFA; font-weight:600;">Slippery (μ=0.20)</span>'


def build_threejs_scene_script(
    ego_speed_kmh: float,
    obstacle_distance: float,
    road_condition: str,
    aeb_warning: str,
    left_hazard: bool,
    right_hazard: bool,
    braking_active: bool,
    camera_mode: str = "chase",
    is_running: bool = True,
    auto_loop: bool = False,
    canvas_height: int = 360,
    frames_data: Optional[List[Dict[str, Any]]] = None,
    timeline_data: Optional[List[Dict[str, Any]]] = None,
    show_rays_init: bool = True,
    show_overlays_init: bool = True,
) -> str:
    """
    Generates the self-contained Three.js 60 FPS scene script.
    When `frames_data` is supplied, plays back the deterministic SafetyEngine
    trajectory with smooth 60 FPS interpolation and invokes `window.onAdasTick(frame, timeline)`.
    """
    road_color_hex, road_roughness, road_metalness, _ = get_road_style(road_condition)
    safe_obs_dist = max(1.5, min(120.0, float(obstacle_distance)))
    ego_speed = max(0.0, float(ego_speed_kmh))
    ego_speed_ms = ego_speed / 3.6

    if aeb_warning in ["CRITICAL", "COLLISION_OCCURRED"]:
        radar_color = "#FF1744"
    elif aeb_warning in ["WARNING", "FCW_ALERT", "DEGRADED"]:
        radar_color = "#F59E0B"
    else:
        radar_color = "#00E5FF"

    def _json_default(obj):
        return obj.item() if hasattr(obj, "item") else str(obj)

    frames_json = json.dumps(frames_data, default=_json_default) if frames_data else "null"
    timeline_json = json.dumps(timeline_data, default=_json_default) if timeline_data else "[]"

    return f"""
        (function() {{
            const container = document.getElementById('canvas-container');
            const fallbackCard = document.getElementById('fallback-card');

            if (typeof THREE === 'undefined') {{
                if (fallbackCard) fallbackCard.style.display = 'block';
                return;
            }}

            const width = container.clientWidth || 760;
            const height = {canvas_height};

            // Static/fallback parameters (also preserves compatibility for standalone mode)
            const egoSpeedKMH = {ego_speed};
            const egoSpeedMS = {ego_speed_ms};
            const obsDistance = {safe_obs_dist};
            const isBraking = {"true" if braking_active else "false"};
            const hasLeftHazard = {"true" if left_hazard else "false"};
            const hasRightHazard = {"true" if right_hazard else "false"};
            const aebWarning = "{aeb_warning}";
            const radarHex = "{radar_color}";
            const frames = {frames_json};
            const timelineEvents = {timeline_json};
            const hasFrames = Array.isArray(frames) && frames.length > 0;
            const autoLoop = {"true" if auto_loop else "false"};

            let playRunning = {"true" if is_running else "false"};
            let showSensorRays = {"true" if show_rays_init else "false"};
            let showDetectionOverlays = {"true" if show_overlays_init else "false"};

            // 1. SCENE SETUP (Graphite / Night Test-Track Palette)
            const scene = new THREE.Scene();
            scene.background = new THREE.Color(0x0D0F13);
            scene.fog = new THREE.Fog(0x0D0F13, 60, 230);

            // 2. CAMERA & RENDERER
            const camera = new THREE.PerspectiveCamera(44, width / height, 0.2, 600);
            let renderer;
            try {{
                renderer = new THREE.WebGLRenderer({{ antialias: true, powerPreference: 'high-performance' }});
            }} catch (e) {{
                if (fallbackCard) fallbackCard.style.display = 'block';
                return;
            }}

            renderer.setSize(width, height);
            renderer.setPixelRatio(Math.min(window.devicePixelRatio || 1, 2));
            container.appendChild(renderer.domElement);

            const controls = new THREE.OrbitControls(camera, renderer.domElement);
            controls.enableDamping = true;
            controls.dampingFactor = 0.06;
            controls.maxPolarAngle = Math.PI / 2.08;
            controls.minDistance = 4.0;
            controls.maxDistance = 140.0;

            const camPresets = {{
                chase: {{ pos: new THREE.Vector3(0, 5.0, -12.5), target: new THREE.Vector3(0, 1.2, 18) }},
                top:   {{ pos: new THREE.Vector3(0, 54, 24),    target: new THREE.Vector3(0, 0, 24) }},
                hood:  {{ pos: new THREE.Vector3(0, 1.4, 1.2),  target: new THREE.Vector3(0, 1.2, 36) }}
            }};

            let activeMode = "{camera_mode}" || 'chase';
            const savedState = window.sessionStorage.getItem('adas_3d_cam_state');
            if (savedState) {{
                try {{
                    const s = JSON.parse(savedState);
                    if (s && s.posX !== undefined) {{
                        camera.position.set(s.posX, s.posY, s.posZ);
                        controls.target.set(s.tarX, s.tarY, s.tarZ);
                        if (s.mode) activeMode = s.mode;
                    }}
                }} catch (e) {{}}
            }} else {{
                const p = camPresets[activeMode] || camPresets.chase;
                camera.position.copy(p.pos);
                controls.target.copy(p.target);
            }}

            window.setCameraMode = function(mode) {{
                activeMode = mode;
                const p = camPresets[mode];
                if (p) {{
                    camera.position.copy(p.pos);
                    controls.target.copy(p.target);
                    saveCamState();
                }}
                document.querySelectorAll('.cam-btn').forEach(b => b.classList.remove('active'));
                const actBtn = document.getElementById('btn-' + mode);
                if (actBtn) actBtn.classList.add('active');
            }};

            document.querySelectorAll('.cam-btn').forEach(b => b.classList.remove('active'));
            const initBtn = document.getElementById('btn-' + activeMode);
            if (initBtn) initBtn.classList.add('active');

            function saveCamState() {{
                try {{
                    window.sessionStorage.setItem('adas_3d_cam_state', JSON.stringify({{
                        posX: camera.position.x, posY: camera.position.y, posZ: camera.position.z,
                        tarX: controls.target.x, tarY: controls.target.y, tarZ: controls.target.z,
                        mode: activeMode
                    }}));
                }} catch (e) {{}}
            }}
            controls.addEventListener('end', saveCamState);

            // 3. LIGHTING
            scene.add(new THREE.AmbientLight(0xd1d5db, 0.85));
            scene.add(new THREE.HemisphereLight(0x9ca3af, 0x111318, 0.5));
            const dirLight = new THREE.DirectionalLight(0xffffff, 0.9);
            dirLight.position.set(20, 45, -15);
            scene.add(dirLight);

            // 4. ROAD SURFACE, LANE TRACKING & SKYLINE
            const ground = new THREE.Mesh(
                new THREE.PlaneGeometry(180, 360),
                new THREE.MeshBasicMaterial({{ color: 0x0B0D11 }})
            );
            ground.rotation.x = -Math.PI / 2;
            ground.position.set(0, -0.04, 70);
            scene.add(ground);

            const roadMat = new THREE.MeshStandardMaterial({{
                color: {road_color_hex},
                roughness: {road_roughness},
                metalness: {road_metalness}
            }});
            const road = new THREE.Mesh(new THREE.PlaneGeometry(13.2, 340), roadMat);
            road.rotation.x = -Math.PI / 2;
            road.position.set(0, 0, 70);
            scene.add(road);

            // Outer shoulder border lines
            const shoulderMat = new THREE.MeshBasicMaterial({{ color: 0x525866 }});
            for (let sx of [-6.4, 6.4]) {{
                const sLine = new THREE.Mesh(new THREE.BoxGeometry(0.16, 0.015, 340), shoulderMat);
                sLine.position.set(sx, 0.01, 70);
                scene.add(sLine);
            }}

            // Ego Lane Boundary Tracking Lines (Green nominal / Amber degraded when Camera offline)
            const trackLineMat = new THREE.MeshBasicMaterial({{ color: 0x22C55E, transparent: true, opacity: 0.78 }});
            const leftTrackLine = new THREE.Mesh(new THREE.BoxGeometry(0.10, 0.02, 240), trackLineMat);
            leftTrackLine.position.set(-1.9, 0.02, 65);
            scene.add(leftTrackLine);

            const rightTrackLine = new THREE.Mesh(new THREE.BoxGeometry(0.10, 0.02, 240), trackLineMat);
            rightTrackLine.position.set(1.9, 0.02, 65);
            scene.add(rightTrackLine);

            // Scrolling lane dashes
            const dashes = [];
            const centerDashGeo = new THREE.BoxGeometry(0.20, 0.02, 3.8);
            const centerDashMat = new THREE.MeshBasicMaterial({{ color: 0xD1D5DB }});
            const outerDashGeo = new THREE.BoxGeometry(0.12, 0.015, 3.4);
            const outerDashMat = new THREE.MeshBasicMaterial({{ color: 0x4B5563 }});

            for (let z = -30; z < 190; z += 9.5) {{
                const cd = new THREE.Mesh(centerDashGeo, centerDashMat);
                cd.position.set(0, 0.018, z);
                scene.add(cd);
                dashes.push(cd);

                for (let lx of [-3.6, 3.6]) {{
                    const od = new THREE.Mesh(outerDashGeo, outerDashMat);
                    od.position.set(lx, 0.014, z);
                    scene.add(od);
                    dashes.push(od);
                }}
            }}

            // Scrolling Roadside Light Poles & Distance Markers (gives clear visual sense of speed)
            const roadsidePoles = [];
            const poleMat = new THREE.MeshStandardMaterial({{ color: 0x4B5563, metalness: 0.5, roughness: 0.4 }});
            const lampMat = new THREE.MeshBasicMaterial({{ color: 0xE2E8F0 }});
            const markerMat = new THREE.MeshBasicMaterial({{ color: 0x22D3EE }});
            for (let side of [-1, 1]) {{
                const px = side * 7.6;
                for (let pz = -20; pz < 190; pz += 22) {{
                    const pGrp = new THREE.Group();
                    const mast = new THREE.Mesh(new THREE.CylinderGeometry(0.09, 0.11, 5.2, 8), poleMat);
                    mast.position.y = 2.6;
                    pGrp.add(mast);

                    const arm = new THREE.Mesh(new THREE.BoxGeometry(1.3, 0.08, 0.08), poleMat);
                    arm.position.set(-side * 0.55, 5.15, 0);
                    pGrp.add(arm);

                    const lamp = new THREE.Mesh(new THREE.BoxGeometry(0.38, 0.09, 0.22), lampMat);
                    lamp.position.set(-side * 1.1, 5.10, 0);
                    pGrp.add(lamp);

                    const reflector = new THREE.Mesh(new THREE.BoxGeometry(0.08, 0.45, 0.16), markerMat);
                    reflector.position.set(-side * 0.14, 1.0, 0);
                    pGrp.add(reflector);

                    pGrp.position.set(px, 0, pz);
                    scene.add(pGrp);
                    roadsidePoles.push(pGrp);
                }}
            }}

            // Roadside Concrete Barrier (for False obstacle near barrier scenario)
            const barrierGroup = new THREE.Group();
            const barrierMat = new THREE.MeshStandardMaterial({{ color: 0x6B7280, roughness: 0.75, metalness: 0.15 }});
            const barrierRail = new THREE.Mesh(new THREE.BoxGeometry(0.55, 0.95, 220), barrierMat);
            barrierRail.position.set(-7.1, 0.48, 70);
            barrierGroup.add(barrierRail);
            const barrierStripeMat = new THREE.MeshBasicMaterial({{ color: 0xF59E0B }});
            for (let bz = -10; bz < 150; bz += 12) {{
                const stripe = new THREE.Mesh(new THREE.BoxGeometry(0.58, 0.14, 1.4), barrierStripeMat);
                stripe.position.set(-7.1, 0.78, bz);
                barrierGroup.add(stripe);
            }}
            barrierGroup.visible = false;
            scene.add(barrierGroup);

            // Distant Minimalist Skyline Backdrop
            const skylineGroup = new THREE.Group();
            const bldgMat = new THREE.MeshBasicMaterial({{ color: 0x161920 }});
            const bldgSeeds = [
                [-46, 18, 7], [-38, 25, 6], [-29, 14, 6], [-21, 28, 7], [-12, 19, 6],
                [-4, 23, 5], [5, 26, 6], [14, 20, 6], [23, 30, 7], [32, 18, 6], [42, 24, 7]
            ];
            for (let b of bldgSeeds) {{
                const bm = new THREE.Mesh(new THREE.BoxGeometry(b[2], b[1], 4), bldgMat);
                bm.position.set(b[0], b[1] / 2, 160);
                skylineGroup.add(bm);
            }}
            scene.add(skylineGroup);

            // 5. EGO VEHICLE
            const egoGroup = new THREE.Group();
            const egoBodyMat = new THREE.MeshStandardMaterial({{
                color: 0x0EA5E9,
                metalness: 0.45,
                roughness: 0.30
            }});
            const chassis = new THREE.Mesh(new THREE.BoxGeometry(1.9, 0.58, 4.1), egoBodyMat);
            chassis.position.y = 0.46;
            egoGroup.add(chassis);

            const chassisEdge = new THREE.LineSegments(
                new THREE.EdgesGeometry(new THREE.BoxGeometry(1.92, 0.60, 4.12)),
                new THREE.LineBasicMaterial({{ color: 0x38BDF8 }})
            );
            chassisEdge.position.y = 0.46;
            egoGroup.add(chassisEdge);

            const cabinMat = new THREE.MeshStandardMaterial({{ color: 0x111827, metalness: 0.65, roughness: 0.2 }});
            const cabin = new THREE.Mesh(new THREE.BoxGeometry(1.42, 0.48, 2.05), cabinMat);
            cabin.position.set(0, 0.94, -0.15);
            egoGroup.add(cabin);

            const brakeHex = isBraking ? 0xFF1744 : 0x38BDF8;
            const brakeMat = new THREE.MeshBasicMaterial({{ color: brakeHex }});
            const tailLeft = new THREE.Mesh(new THREE.BoxGeometry(0.42, 0.10, 0.06), brakeMat);
            tailLeft.position.set(-0.62, 0.52, -2.07);
            egoGroup.add(tailLeft);
            const tailRight = new THREE.Mesh(new THREE.BoxGeometry(0.42, 0.10, 0.06), brakeMat);
            tailRight.position.set(0.62, 0.52, -2.07);
            egoGroup.add(tailRight);

            if (isBraking) {{
                egoGroup.rotation.x = -0.052;
            }}
            scene.add(egoGroup);

            // 6. PLANNED PATH vs VEHICLE CURRENT PATH OVERLAYS
            const overlaysGroup = new THREE.Group();
            scene.add(overlaysGroup);

            // Planned Path: straight dashed cyan trajectory along target lane center (x=0)
            const plannedPoints = [];
            for (let z = 2.2; z <= 38.0; z += 1.8) {{
                plannedPoints.push(new THREE.Vector3(0, 0.05, z));
            }}
            const plannedGeo = new THREE.BufferGeometry().setFromPoints(plannedPoints);
            const plannedMat = new THREE.LineDashedMaterial({{
                color: 0x22D3EE, dashSize: 1.4, gapSize: 0.8, transparent: true, opacity: 0.85
            }});
            const plannedLine = new THREE.Line(plannedGeo, plannedMat);
            plannedLine.computeLineDistances();
            overlaysGroup.add(plannedLine);

            // Current Path: solid trajectory predicted from ego_x & steering angle
            const CUR_PATH_SEGS = 18;
            const curPathPoints = [];
            for (let i = 0; i <= CUR_PATH_SEGS; i++) {{
                curPathPoints.push(new THREE.Vector3(0, 0.07, 2.2 + i * 1.9));
            }}
            const curPathGeo = new THREE.BufferGeometry().setFromPoints(curPathPoints);
            const curPathMat = new THREE.LineBasicMaterial({{ color: 0xF59E0B, transparent: true, opacity: 0.95 }});
            const curPathLine = new THREE.Line(curPathGeo, curPathMat);
            overlaysGroup.add(curPathLine);

            function updatePaths(egoX, steerDeg) {{
                const posAttr = curPathLine.geometry.attributes.position;
                const steerRad = (steerDeg || 0) * (Math.PI / 180.0);
                for (let i = 0; i <= CUR_PATH_SEGS; i++) {{
                    const dz = i * 1.9;
                    const z = 2.2 + dz;
                    // Screen X = -pythonX; positive steerRight moves screen-left negative (-X)
                    const curveOffset = -Math.sin(steerRad) * (dz * 0.42);
                    posAttr.setXYZ(i, -egoX + curveOffset, 0.07, z);
                }}
                posAttr.needsUpdate = true;
                const isDeviating = Math.abs(egoX) > 0.08 || Math.abs(steerDeg) > 1.5;
                curPathMat.color.setHex(isDeviating ? 0xF59E0B : 0xE5E7EB);
            }}
            updatePaths(0, 0);

            // Helper to create crisp floating Sprite labels (distance + relative speed)
            function createVehicleLabelSprite() {{
                const c = document.createElement('canvas');
                c.width = 460;
                c.height = 84;
                const ctx = c.getContext('2d');
                const tex = new THREE.CanvasTexture(c);
                const mat = new THREE.SpriteMaterial({{ map: tex, transparent: true, depthTest: false }});
                const spr = new THREE.Sprite(mat);
                spr.scale.set(6.4, 1.18, 1);
                return {{ sprite: spr, canvas: c, ctx: ctx, tex: tex }};
            }}

            function drawBadgeLabel(lblObj, titleText, subText, accentHex) {{
                const ctx = lblObj.ctx;
                ctx.clearRect(0, 0, 460, 84);
                ctx.fillStyle = 'rgba(13, 15, 19, 0.88)';
                ctx.strokeStyle = accentHex;
                ctx.lineWidth = 2.5;
                ctx.beginPath();
                ctx.rect(12, 8, 436, 68);
                ctx.fill();
                ctx.stroke();

                ctx.font = '600 22px Inter, Segoe UI, sans-serif';
                ctx.textAlign = 'center';
                ctx.fillStyle = '#F1F3F6';
                ctx.fillText(titleText, 230, 36);

                ctx.font = '500 18px Consolas, monospace';
                ctx.fillStyle = accentHex;
                ctx.fillText(subText, 230, 62);
                lblObj.tex.needsUpdate = true;
            }}

            // 7. LEAD VEHICLE / OBSTACLE + BOUNDING OVERLAY + LABEL
            const obsGroup = new THREE.Group();
            const obsBody = new THREE.Mesh(
                new THREE.BoxGeometry(1.85, 1.35, 4.0),
                new THREE.MeshStandardMaterial({{ color: 0xEA580C, roughness: 0.4, metalness: 0.25 }})
            );
            obsBody.position.set(0, 0.72, 2.0);
            obsGroup.add(obsBody);

            const obsCab = new THREE.Mesh(new THREE.BoxGeometry(1.45, 0.48, 1.8), cabinMat);
            obsCab.position.set(0, 1.55, 1.9);
            obsGroup.add(obsCab);

            const bboxMat = new THREE.LineBasicMaterial({{ color: 0xFB923C, transparent: true, opacity: 0.95 }});
            const bbox = new THREE.LineSegments(
                new THREE.EdgesGeometry(new THREE.BoxGeometry(2.3, 2.2, 4.4)),
                bboxMat
            );
            bbox.position.set(0, 1.05, 2.0);
            overlaysGroup.add(bbox);

            const obsLabel = createVehicleLabelSprite();
            obsLabel.sprite.position.set(0, 2.85, 2.0);
            obsGroup.add(obsLabel.sprite);

            drawBadgeLabel(obsLabel, 'OBSTACLE ' + obsDistance.toFixed(1) + ' m', 'Rel: ' + (-egoSpeedKMH).toFixed(0) + ' km/h', '#FB923C');
            obsGroup.position.set(0, 0, 2.05 + obsDistance);
            scene.add(obsGroup);

            // Ghost Barrier Echo Marker (for False obstacle detection near a barrier)
            const ghostGroup = new THREE.Group();
            const ghostBox = new THREE.LineSegments(
                new THREE.EdgesGeometry(new THREE.BoxGeometry(2.0, 1.6, 2.6)),
                new THREE.LineBasicMaterial({{ color: 0xF59E0B, transparent: true, opacity: 0.9 }})
            );
            ghostBox.position.set(-4.6, 0.9, 22.0);
            ghostGroup.add(ghostBox);
            const ghostLabel = createVehicleLabelSprite();
            ghostLabel.sprite.position.set(-4.6, 2.45, 22.0);
            drawBadgeLabel(ghostLabel, 'GHOST ECHO 22.0 m', 'Barrier reflection (unconfirmed)', '#F59E0B');
            ghostGroup.add(ghostLabel.sprite);
            ghostGroup.visible = false;
            overlaysGroup.add(ghostGroup);

            // 8. SENSOR RAYS GROUP (Volumetric Cone + 19 LiDAR Fan Rays + Endpoint Dots)
            const raysGroup = new THREE.Group();
            scene.add(raysGroup);

            const radarDist = Math.max(1.8, Math.min(100.0, obsDistance));
            const coneRadius = Math.max(2.4, radarDist * 0.22);
            const coneGeo = new THREE.ConeGeometry(coneRadius, radarDist, 32, 1, true);
            coneGeo.translate(0, -radarDist / 2, 0);
            coneGeo.rotateX(-Math.PI / 2);

            const isCriticalInit = aebWarning === "CRITICAL" || aebWarning === "COLLISION_OCCURRED";
            const isWarningInit = aebWarning === "WARNING" || aebWarning === "FCW_ALERT" || aebWarning === "DEGRADED";

            const coneMat = new THREE.MeshBasicMaterial({{
                color: new THREE.Color(radarHex),
                transparent: true,
                opacity: isCriticalInit ? 0.26 : (isWarningInit ? 0.18 : 0.10),
                side: THREE.DoubleSide,
                depthWrite: false
            }});
            const radarCone = new THREE.Mesh(coneGeo, coneMat);
            radarCone.position.set(0, 0.55, 2.05);
            raysGroup.add(radarCone);

            const RAY_COUNT = 19;
            const rayLines = [];
            const rayDots = [];
            const rayDotGeo = new THREE.SphereGeometry(0.10, 8, 8);
            const rayBaseMat = new THREE.LineBasicMaterial({{ color: new THREE.Color(radarHex), transparent: true, opacity: 0.7 }});
            const rayDotMat = new THREE.MeshBasicMaterial({{ color: new THREE.Color(radarHex), transparent: true, opacity: 0.9 }});

            for (let i = 0; i < RAY_COUNT; i++) {{
                const t = (i / (RAY_COUNT - 1)) * 2 - 1;
                const angle = t * 0.52;
                const lineGeo = new THREE.BufferGeometry().setFromPoints([
                    new THREE.Vector3(0, 0.52, 2.05),
                    new THREE.Vector3(Math.sin(angle) * 18, 0.42, 2.05 + Math.cos(angle) * 18)
                ]);
                const line = new THREE.Line(lineGeo, rayBaseMat);
                raysGroup.add(line);
                rayLines.push({{ line: line, angle: angle }});

                const dot = new THREE.Mesh(rayDotGeo, rayDotMat);
                raysGroup.add(dot);
                rayDots.push(dot);
            }}

            function updateLidarRays(egoThreeX, curObsDist, hasRealObs, radarOk, timeSec) {{
                raysGroup.visible = showSensorRays && radarOk;
                if (!raysGroup.visible) return;

                const originX = egoThreeX;
                const originZ = 2.05;
                const obsFrontZ = 2.05 + curObsDist;
                radarCone.position.x = egoThreeX;

                for (let i = 0; i < RAY_COUNT; i++) {{
                    const item = rayLines[i];
                    const jitter = Math.sin(timeSec * 4.0 + i * 0.85) * 0.01;
                    const ang = item.angle + jitter;
                    const dirX = Math.sin(ang);
                    const dirZ = Math.cos(ang);

                    let maxLen = 20.0 + Math.sin(i * 1.7) * 2.0;
                    if (hasRealObs && curObsDist > 0.4) {{
                        const tHit = (obsFrontZ - originZ) / dirZ;
                        const hitX = originX + dirX * tHit;
                        if (tHit > 0 && tHit < maxLen && Math.abs(hitX) <= 1.25) {{
                            maxLen = tHit;
                        }}
                    }}

                    const endX = originX + dirX * maxLen;
                    const endZ = originZ + dirZ * maxLen;
                    const posAttr = item.line.geometry.attributes.position;
                    posAttr.setXYZ(0, originX, 0.52, originZ);
                    posAttr.setXYZ(1, endX, 0.42, endZ);
                    posAttr.needsUpdate = true;
                    rayDots[i].position.set(endX, 0.42, endZ);
                }}
            }}
            updateLidarRays(0, obsDistance, true, true, 0);

            // 9. INDEPENDENT LEFT (+X = 3.6) & RIGHT (-X = -3.6) BLIND-SPOT ZONES + NEARBY TRAFFIC POOL
            function createBlindSpotZone(laneX, isHazard) {{
                const zoneGroup = new THREE.Group();
                const zColor = isHazard ? 0xF59E0B : 0x374151;
                const zOpacity = isHazard ? 0.28 : 0.06;

                const planeGeo = new THREE.PlaneGeometry(3.0, 8.2);
                const planeMat = new THREE.MeshBasicMaterial({{
                    color: zColor, transparent: true, opacity: zOpacity,
                    side: THREE.DoubleSide, depthWrite: false
                }});
                const plane = new THREE.Mesh(planeGeo, planeMat);
                plane.rotation.x = -Math.PI / 2;
                plane.position.set(0, 0.02, -1.6);
                zoneGroup.add(plane);

                const edgeMat = new THREE.LineBasicMaterial({{ color: zColor, transparent: true, opacity: isHazard ? 0.88 : 0.22 }});
                const edge = new THREE.LineSegments(new THREE.EdgesGeometry(planeGeo), edgeMat);
                edge.rotation.x = -Math.PI / 2;
                edge.position.set(0, 0.025, -1.6);
                zoneGroup.add(edge);

                zoneGroup.position.set(laneX, 0, 0);
                overlaysGroup.add(zoneGroup);
                return {{ group: zoneGroup, plane: plane, edgeMat: edgeMat, isHazard: isHazard }};
            }}

            const leftZone = createBlindSpotZone(3.6, hasLeftHazard);
            const rightZone = createBlindSpotZone(-3.6, hasRightHazard);

            // Pool of 4 adjacent traffic vehicles with live distance + relative speed labels
            const trafficPool = [];
            for (let i = 0; i < 4; i++) {{
                const carGrp = new THREE.Group();
                const body = new THREE.Mesh(
                    new THREE.BoxGeometry(1.8, 0.56, 3.9),
                    new THREE.MeshStandardMaterial({{ color: 0xF59E0B, roughness: 0.38, metalness: 0.3 }})
                );
                body.position.y = 0.46;
                carGrp.add(body);
                const cab = new THREE.Mesh(new THREE.BoxGeometry(1.38, 0.46, 1.9), cabinMat);
                cab.position.set(0, 0.92, -0.1);
                carGrp.add(cab);

                const lbl = createVehicleLabelSprite();
                lbl.sprite.position.set(0, 2.25, 0);
                carGrp.add(lbl.sprite);

                carGrp.visible = false;
                scene.add(carGrp);
                trafficPool.push({{ group: carGrp, label: lbl, body: body }});
            }}

            // Static hazard vehicles if running standalone without deterministic frames
            if (!hasFrames) {{
                let idx = 0;
                if (hasLeftHazard) {{
                    trafficPool[idx].group.visible = true;
                    trafficPool[idx].group.position.set(3.6, 0, -1.6);
                    drawBadgeLabel(trafficPool[idx].label, 'LEFT BSD 1.6 m', 'Rel: +0 km/h', '#F59E0B');
                    idx++;
                }}
                if (hasRightHazard) {{
                    trafficPool[idx].group.visible = true;
                    trafficPool[idx].group.position.set(-3.6, 0, -1.6);
                    drawBadgeLabel(trafficPool[idx].label, 'RIGHT BSD 1.6 m', 'Rel: +0 km/h', '#F59E0B');
                }}
            }}

            // 10. PLAYBACK & CONTROLS API
            let playTime = 0.0;
            let lastNow = performance.now();
            let lastHudSync = 0;
            const totalDuration = hasFrames ? frames[frames.length - 1].t : 12.0;

            window.simControl = function(cmd) {{
                if (cmd === 'play') {{
                    if (hasFrames && playTime >= totalDuration - 0.05) playTime = 0.0;
                    playRunning = true;
                }} else if (cmd === 'pause') {{
                    playRunning = false;
                }} else if (cmd === 'reset') {{
                    playRunning = false;
                    playTime = 0.0;
                }} else if (cmd === 'replay') {{
                    playTime = 0.0;
                    playRunning = true;
                }}
                lastHudSync = 0; // Force immediate HUD/banner refresh
                if (typeof window.onPlayStateChange === 'function') {{
                    window.onPlayStateChange(playRunning, playTime);
                }}
            }};

            window.setOverlaysVisible = function(raysVisible, overlaysVisible) {{
                showSensorRays = !!raysVisible;
                showDetectionOverlays = !!overlaysVisible;
                overlaysGroup.visible = showDetectionOverlays;
                for (let tp of trafficPool) {{
                    tp.label.sprite.visible = showDetectionOverlays;
                }}
                obsLabel.sprite.visible = showDetectionOverlays;
            }};
            window.setOverlaysVisible(showSensorRays, showDetectionOverlays);

            function lerp(a, b, alpha) {{ return a + (b - a) * alpha; }}

            function sampleFrame(t) {{
                if (!hasFrames) return null;
                const clamped = Math.max(0, Math.min(totalDuration, t));
                const dtStep = 0.05;
                const idx = Math.min(frames.length - 1, Math.floor(clamped / dtStep));
                const nextIdx = Math.min(frames.length - 1, idx + 1);
                const f0 = frames[idx];
                const f1 = frames[nextIdx];
                const alpha = nextIdx > idx ? (clamped - f0.t) / Math.max(0.001, f1.t - f0.t) : 0.0;

                return {{
                    ...f0,
                    t: clamped,
                    ego_x: lerp(f0.ego_x, f1.ego_x, alpha),
                    speed_kmh: lerp(f0.speed_kmh, f1.speed_kmh, alpha),
                    steer_deg: lerp(f0.steer_deg, f1.steer_deg, alpha),
                    brake_pct: lerp(f0.brake_pct, f1.brake_pct, alpha),
                    obs_ground_truth: lerp(f0.obs_ground_truth, f1.obs_ground_truth, alpha),
                    obs_dist: (f0.obs_dist !== null && f1.obs_dist !== null) ? lerp(f0.obs_dist, f1.obs_dist, alpha) : null,
                }};
            }}

            function animate(now) {{
                requestAnimationFrame(animate);
                const dt = Math.min(0.05, Math.max(0.001, (now - lastNow) / 1000.0));
                lastNow = now;

                if (playRunning) {{
                    playTime += dt;
                    if (hasFrames && playTime >= totalDuration) {{
                        if (autoLoop) {{
                            playTime = 0.0;
                        }} else {{
                            playTime = totalDuration;
                            playRunning = false;
                            if (typeof window.onPlayStateChange === 'function') {{
                                window.onPlayStateChange(false, playTime);
                            }}
                        }}
                    }}
                }}

                const fr = hasFrames ? sampleFrame(playTime) : null;
                const activeSpeedMS = fr ? (fr.speed_kmh / 3.6) : egoSpeedMS;
                const activeEgoX = fr ? fr.ego_x : 0.0;
                const activeSteer = fr ? fr.steer_deg : 0.0;
                const activeBrakePct = fr ? fr.brake_pct : (isBraking ? 100 : 0);
                const activeObsGT = fr ? fr.obs_ground_truth : obsDistance;
                const activeObsDist = fr ? fr.obs_dist : obsDistance;
                const hasRealObs = fr ? fr.has_real_obstacle : true;
                const radarOk = fr ? fr.radar_ok : true;
                const cameraOk = fr ? fr.camera_ok : true;
                const leftOccupied = fr ? fr.left_blocked : hasLeftHazard;
                const rightOccupied = fr ? fr.right_blocked : hasRightHazard;

                // 1. Scroll road dashes and roadside poles at vehicle speed (when running)
                const scrollDist = (playRunning || !hasFrames) ? (activeSpeedMS * dt) : 0.0;
                for (let d of dashes) {{
                    d.position.z -= scrollDist;
                    if (d.position.z < -30) d.position.z += 220;
                }}
                for (let rp of roadsidePoles) {{
                    rp.position.z -= scrollDist;
                    if (rp.position.z < -20) rp.position.z += 210;
                }}

                // 2. Ego lateral pose (Three.js X = -Python X) & braking nose-dive
                egoGroup.position.x = -activeEgoX;
                egoGroup.rotation.y = activeSteer * -0.008;
                egoGroup.rotation.x = activeBrakePct >= 75 ? -0.052 : (activeBrakePct > 0 ? -0.022 : 0.0);
                brakeMat.color.setHex(activeBrakePct > 0 ? 0xFF1744 : 0x38BDF8);

                // Lane tracking color reflects Camera health
                trackLineMat.color.setHex(cameraOk ? 0x22C55E : 0xF59E0B);
                trackLineMat.opacity = cameraOk ? 0.78 : 0.35;

                // 3. Planned vs Current Path
                updatePaths(activeEgoX, activeSteer);

                // 4. Lead vehicle / obstacle visibility & bbox
                obsGroup.visible = hasRealObs || (activeObsGT < 95);
                obsGroup.position.z = 2.05 + activeObsGT;
                bbox.visible = showDetectionOverlays && obsGroup.visible && radarOk;
                bbox.position.z = 2.05 + activeObsGT + 2.0;

                // Roadside barrier & ghost echo
                barrierGroup.visible = fr ? !!fr.barrier_present : false;
                ghostGroup.visible = fr ? (!!fr.false_barrier_echo && showDetectionOverlays) : false;

                // 5. Independent Left & Right Blind-Spot Zone Highlights
                leftZone.plane.material.color.setHex(leftOccupied ? 0xF59E0B : 0x374151);
                leftZone.plane.material.opacity = leftOccupied ? 0.28 : 0.06;
                leftZone.edgeMat.color.setHex(leftOccupied ? 0xF59E0B : 0x374151);
                leftZone.edgeMat.opacity = leftOccupied ? 0.88 : 0.22;

                rightZone.plane.material.color.setHex(rightOccupied ? 0xF59E0B : 0x374151);
                rightZone.plane.material.opacity = rightOccupied ? 0.28 : 0.06;
                rightZone.edgeMat.color.setHex(rightOccupied ? 0xF59E0B : 0x374151);
                rightZone.edgeMat.opacity = rightOccupied ? 0.88 : 0.22;

                // 6. Dynamic radar cone & LiDAR rays
                const isCrit = fr ? (fr.warning_level === 'CRITICAL' || fr.crash_confirmed) : isCriticalInit;
                const isWarn = fr ? (fr.warning_level === 'WARNING' || fr.warning_level === 'FCW_ALERT' || fr.warning_level === 'DEGRADED') : isWarningInit;
                const dynHex = isCrit ? '#FF1744' : (isWarn ? '#F59E0B' : '#00E5FF');
                coneMat.color.set(dynHex);
                rayBaseMat.color.set(dynHex);
                rayDotMat.color.set(dynHex);
                bboxMat.color.set(isCrit ? 0xFF1744 : 0xFB923C);

                if (isCrit) {{
                    const pulse = 0.5 + 0.5 * Math.sin(now * 0.012);
                    coneMat.opacity = 0.25 + 0.3 * pulse;
                }} else if (isWarn) {{
                    coneMat.opacity = 0.16;
                }} else {{
                    coneMat.opacity = 0.09;
                }}

                updateLidarRays(-activeEgoX, activeObsGT, hasRealObs, radarOk, playTime);

                // 7. Update nearby vehicles & floating labels (~20 Hz)
                if (now - lastHudSync > 50) {{
                    lastHudSync = now;

                    if (fr) {{
                        const leadDistStr = activeObsDist !== null ? (activeObsDist.toFixed(1) + ' m') : 'Unavailable';
                        const leadTitle = (fr.obs_speed_kmh < 1.0 ? 'OBSTACLE ' : 'LEAD ') + leadDistStr;
                        const leadRel = (fr.obs_rel_speed_kmh >= 0 ? '+' : '') + fr.obs_rel_speed_kmh.toFixed(0) + ' km/h';
                        drawBadgeLabel(obsLabel, leadTitle, 'Rel: ' + leadRel, isCrit ? '#EF4444' : '#FB923C');

                        const nearby = fr.nearby || [];
                        for (let i = 0; i < trafficPool.length; i++) {{
                            if (i < nearby.length) {{
                                const nv = nearby[i];
                                const tp = trafficPool[i];
                                tp.group.visible = true;
                                tp.group.position.set(-nv.x, 0, nv.rel_y);
                                const relSign = nv.rel_speed_kmh >= 0 ? '+' : '';
                                const distTxt = Math.abs(nv.rel_y).toFixed(1) + ' m';
                                drawBadgeLabel(tp.label, nv.role + ' ' + distTxt, 'Rel: ' + relSign + nv.rel_speed_kmh.toFixed(0) + ' km/h', '#F59E0B');
                            }} else {{
                                trafficPool[i].group.visible = false;
                            }}
                        }}

                        if (typeof window.onAdasTick === 'function') {{
                            window.onAdasTick(fr, timelineEvents, playRunning, totalDuration);
                        }}
                    }}
                }}

                controls.update();
                renderer.render(scene, camera);
            }}

            requestAnimationFrame(animate);

            window.addEventListener('resize', () => {{
                const w = container.clientWidth || 760;
                camera.aspect = w / height;
                camera.updateProjectionMatrix();
                renderer.setSize(w, height);
            }});
        }})();
    """


def generate_webgl_3d_html(
    ego_speed_kmh: float,
    obstacle_distance: float,
    road_condition: str,
    aeb_warning: str,
    left_hazard: bool,
    right_hazard: bool,
    braking_active: bool,
    camera_mode: str = "chase"
) -> str:
    """Standalone Three.js 3D viewport HTML (used by unit tests and embedded previews)."""
    _, _, _, road_condition_badge = get_road_style(road_condition)
    if aeb_warning in ["CRITICAL", "COLLISION_OCCURRED"]:
        radar_color = "#FF1744"
        radar_label = "CRITICAL HAZARD"
    elif aeb_warning in ["WARNING", "FCW_ALERT"]:
        radar_color = "#F59E0B"
        radar_label = "COLLISION WARNING"
    else:
        radar_color = "#00E5FF"
        radar_label = "SAFE CLEAR"

    safe_obs_dist = max(1.5, min(100.0, float(obstacle_distance)))
    ego_speed = max(0.0, float(ego_speed_kmh))

    scene_js = build_threejs_scene_script(
        ego_speed_kmh=ego_speed_kmh,
        obstacle_distance=obstacle_distance,
        road_condition=road_condition,
        aeb_warning=aeb_warning,
        left_hazard=left_hazard,
        right_hazard=right_hazard,
        braking_active=braking_active,
        camera_mode=camera_mode,
    )

    return f"""<!DOCTYPE html>
<html>
<head>
    <meta charset="utf-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <style>
        * {{ box-sizing: border-box; }}
        html, body {{
            margin: 0; padding: 0; width: 100%; height: 100%;
            overflow: hidden; background-color: #0D0F13;
            font-family: 'Inter', -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
            user-select: none;
        }}
        #canvas-container {{
            width: 100%; height: 470px; position: relative; background: #0D0F13;
        }}
        #hud-overlay {{
            position: absolute; top: 10px; left: 10px;
            background: rgba(17, 19, 24, 0.88);
            border: 1px solid rgba(241, 243, 246, 0.12);
            border-radius: 8px; padding: 7px 12px; color: #F1F3F6;
            font-size: 11.5px; pointer-events: none; z-index: 10; line-height: 1.4;
        }}
        .hud-row {{ display: flex; align-items: center; gap: 8px; }}
        .hud-value {{ color: #22D3EE; font-weight: 600; font-size: 13px; font-variant-numeric: tabular-nums; }}
        #camera-toolbar {{
            position: absolute; top: 10px; right: 10px; display: flex; gap: 6px; z-index: 10;
        }}
        .cam-btn {{
            background: rgba(20, 22, 27, 0.9); border: 1px solid rgba(241, 243, 246, 0.12);
            border-radius: 6px; color: #9CA3AF; padding: 5px 10px; font-size: 11px;
            font-weight: 500; cursor: pointer;
        }}
        .cam-btn.active {{
            background: #20242C; border-color: #22D3EE; color: #F1F3F6;
        }}
        #fallback-card {{
            display: none; position: absolute; top: 50%; left: 50%;
            transform: translate(-50%, -50%); background: #14161B;
            border: 1px solid #EF4444; border-radius: 10px; padding: 20px;
            text-align: center; color: #F1F3F6; max-width: 400px; z-index: 100;
        }}
    </style>
    <script src="https://cdnjs.cloudflare.com/ajax/libs/three.js/r128/three.min.js"></script>
    <script src="https://cdn.jsdelivr.net/npm/three@0.128.0/examples/js/controls/OrbitControls.js"></script>
</head>
<body>
    <div id="canvas-container">
        <div id="hud-overlay">
            <div class="hud-row">
                <span style="color:#22C55E; font-weight:600;">LANE TRACKING: ACTIVE</span>
                <span style="color:#4B5563;">|</span>
                <span>Speed: <span class="hud-value">{ego_speed:.1f} km/h</span></span>
                <span style="color:#4B5563;">|</span>
                <span>Obstacle: <span class="hud-value">{safe_obs_dist:.1f} m</span></span>
            </div>
            <div class="hud-row" style="margin-top:2px;">
                <span>Radar AEB: <span style="color:{radar_color}; font-weight:600;">{radar_label}</span></span>
                <span style="color:#4B5563;">|</span>
                <span>Road: {road_condition_badge}</span>
            </div>
            {"<div style='color:#EF4444; font-weight:600; font-size:11px; margin-top:2px;'>AUTONOMOUS BRAKING ACTIVE (Nose Dive)</div>" if braking_active else ""}
        </div>

        <div id="camera-toolbar">
            <button id="btn-chase" class="cam-btn active" onclick="setCameraMode('chase')">Chase</button>
            <button id="btn-top" class="cam-btn" onclick="setCameraMode('top')">Top-Down</button>
            <button id="btn-hood" class="cam-btn" onclick="setCameraMode('hood')">Driver Hood</button>
        </div>

        <div id="fallback-card">
            <h3 style="margin:0 0 8px 0; color:#EF4444;">3D WebGL Initialization Failed</h3>
            <p style="font-size:12px; color:#9CA3AF; margin:0;">Please verify WebGL hardware acceleration is enabled in your browser.</p>
        </div>
    </div>
    <script>
        {scene_js}
    </script>
</body>
</html>
"""
