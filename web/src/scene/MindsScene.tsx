import { Canvas, useFrame, useThree } from "@react-three/fiber";
import { useEffect, useMemo, useRef, useState } from "react";
import * as THREE from "three";
import { OrbitControls } from "three/examples/jsm/controls/OrbitControls.js";

import { frictionColor } from "../lib/color";

const START = new THREE.Vector3(-3.2, -0.2, 0);
const END = new THREE.Vector3(3, 0, 0);
const CURVE = new THREE.QuadraticBezierCurve3(START, new THREE.Vector3(0, 2.4, 0.6), END);

function Controls({ touch }: { touch: boolean }) {
  const { camera, gl, size } = useThree();
  // Pull the camera back on narrow screens so both minds stay in view.
  useEffect(() => {
    const halfWidth = 4.8;
    camera.position.z = Math.max(8.5, halfWidth / (Math.tan((42 / 2) * Math.PI / 180) * (size.width / size.height)));
  }, [camera, size]);
  const ref = useRef<OrbitControls | null>(null);
  useEffect(() => {
    const c = new OrbitControls(camera, gl.domElement);
    Object.assign(c, { enableZoom: false, enablePan: false, enableDamping: true, enableRotate: !touch, minPolarAngle: 1.1, maxPolarAngle: 2.0, minAzimuthAngle: -0.7, maxAzimuthAngle: 0.7 });
    if (touch) gl.domElement.style.touchAction = "pan-y";
    ref.current = c;
    return () => c.dispose();
  }, [camera, gl, touch]);
  useFrame(() => ref.current?.update());
  return null;
}

function Dust() {
  const ref = useRef<THREE.Points>(null);
  const positions = useMemo(() => {
    const a = new Float32Array(600 * 3);
    for (let i = 0; i < a.length; i++) a[i] = (Math.random() - 0.5) * 18;
    return a;
  }, []);
  useFrame((_, d) => { if (ref.current) ref.current.rotation.y += d * 0.02; });
  return (
    <points ref={ref}>
      <bufferGeometry><bufferAttribute attach="attributes-position" args={[positions, 3]} /></bufferGeometry>
      <pointsMaterial size={0.035} color="#c4b5fd" transparent opacity={0.55} />
    </points>
  );
}

function You() {
  const ref = useRef<THREE.Mesh>(null);
  useFrame(({ clock }) => { if (ref.current) ref.current.position.y = START.y + Math.sin(clock.elapsedTime * 1.2) * 0.12; });
  return (
    <group>
      <mesh ref={ref} position={START}>
        <sphereGeometry args={[0.55, 48, 48]} />
        <meshStandardMaterial color="#8b5cf6" emissive="#7c3aed" emissiveIntensity={0.9} roughness={0.3} />
      </mesh>
      <mesh position={START}>
        <sphereGeometry args={[0.85, 32, 32]} />
        <meshBasicMaterial color="#8b5cf6" transparent opacity={0.08} />
      </mesh>
    </group>
  );
}

function Mind({ color, impact }: { color: string; impact: number }) {
  const shell = useRef<THREE.Group>(null);
  const core = useRef<THREE.Mesh>(null);
  const ring = useRef<THREE.Mesh>(null);
  const target = useMemo(() => new THREE.Color(color), [color]);
  const geo = useMemo(() => new THREE.IcosahedronGeometry(1.35, 1), []);
  const nodes = useMemo(() => {
    const pos = geo.getAttribute("position");
    const seen = new Map<string, THREE.Vector3>();
    for (let i = 0; i < pos.count; i++) {
      const v = new THREE.Vector3().fromBufferAttribute(pos, i);
      seen.set(v.toArray().map((n) => n.toFixed(2)).join(), v);
    }
    return [...seen.values()];
  }, [geo]);
  const since = useRef(99);
  useEffect(() => { if (impact) since.current = 0; }, [impact]);

  useFrame(({ clock }, d) => {
    since.current += d;
    const t = clock.elapsedTime;
    if (shell.current) { shell.current.rotation.y += d * 0.25; shell.current.rotation.x = Math.sin(t * 0.3) * 0.2; }
    if (core.current) {
      const m = core.current.material as THREE.MeshStandardMaterial;
      m.color.lerp(target, 0.06); m.emissive.lerp(target, 0.06);
      const pulse = Math.max(0, 1 - since.current * 1.5);
      core.current.scale.setScalar(1 + Math.sin(t * 2) * 0.04 + pulse * 0.35);
    }
    if (ring.current) {
      const p = Math.min(1, since.current / 1.1);
      ring.current.scale.setScalar(0.6 + p * 2.2);
      (ring.current.material as THREE.MeshBasicMaterial).opacity = (1 - p) * 0.7;
      (ring.current.material as THREE.MeshBasicMaterial).color.lerp(target, 0.2);
    }
  });

  return (
    <group position={END}>
      <group ref={shell}>
        <lineSegments>
          <wireframeGeometry args={[geo]} />
          <lineBasicMaterial color="#c4b5fd" transparent opacity={0.35} />
        </lineSegments>
        {nodes.map((v, i) => (
          <mesh key={i} position={v}><sphereGeometry args={[0.05, 10, 10]} /><meshBasicMaterial color="#e9d5ff" /></mesh>
        ))}
      </group>
      <mesh ref={core}>
        <sphereGeometry args={[0.6, 48, 48]} />
        <meshStandardMaterial color="#a78bfa" emissive="#a78bfa" emissiveIntensity={1.1} roughness={0.2} />
      </mesh>
      <mesh ref={ring} rotation={[Math.PI / 2, 0, 0]}>
        <torusGeometry args={[1, 0.02, 8, 64]} />
        <meshBasicMaterial color="#a78bfa" transparent opacity={0} />
      </mesh>
    </group>
  );
}

function Pulse({ sendKey, color, onArrive }: { sendKey: number; color: string; onArrive: () => void }) {
  const ref = useRef<THREE.Group>(null);
  const progress = useRef(1);
  const arrived = useRef(true);
  useEffect(() => { if (sendKey) { progress.current = 0; arrived.current = false; } }, [sendKey]);
  useFrame((_, d) => {
    if (!ref.current) return;
    if (progress.current < 1) progress.current = Math.min(1, progress.current + d * 0.8);
    else if (!arrived.current) { arrived.current = true; onArrive(); }
    ref.current.visible = progress.current < 1;
    ref.current.position.copy(CURVE.getPoint(progress.current));
  });
  return (
    <group ref={ref} visible={false}>
      <mesh><sphereGeometry args={[0.13, 24, 24]} /><meshBasicMaterial color="#ffffff" /></mesh>
      <mesh><sphereGeometry args={[0.32, 24, 24]} /><meshBasicMaterial color={color} transparent opacity={0.35} /></mesh>
    </group>
  );
}

function Path() {
  const geo = useMemo(() => new THREE.TubeGeometry(CURVE, 64, 0.015, 8, false), []);
  return <mesh geometry={geo}><meshBasicMaterial color="#a78bfa" transparent opacity={0.35} /></mesh>;
}

export default function MindsScene({ friction, sendKey, onArrive }: { friction: number | null; sendKey: number; onArrive: () => void }) {
  const wrap = useRef<HTMLDivElement>(null);
  const [visible, setVisible] = useState(true);
  const [touch, setTouch] = useState(false);
  const [impact, setImpact] = useState(0);
  useEffect(() => {
    setTouch(matchMedia("(pointer: coarse)").matches);
    const io = new IntersectionObserver(([e]) => setVisible(e!.isIntersecting));
    if (wrap.current) io.observe(wrap.current);
    return () => io.disconnect();
  }, []);
  const color = frictionColor(friction);
  return (
    <div ref={wrap} className="size-full [mask-image:radial-gradient(ellipse_70%_70%_at_center,black_55%,transparent_100%)]">
      <Canvas dpr={[1, 1.75]} frameloop={visible ? "always" : "never"} camera={{ position: [0, 0.6, 8.5], fov: 42 }} gl={{ antialias: true, alpha: true }}>
        <ambientLight intensity={0.6} />
        <pointLight position={[0, 4, 5]} intensity={40} color="#ddd6fe" />
        <Controls touch={touch} />
        <Dust />
        <You />
        <Path />
        <Mind color={color} impact={impact} />
        <Pulse sendKey={sendKey} color={color} onArrive={() => { setImpact((n) => n + 1); onArrive(); }} />
      </Canvas>
    </div>
  );
}
