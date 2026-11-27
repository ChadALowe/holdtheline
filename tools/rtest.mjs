import RAPIER from '@dimforge/rapier3d-compat';
await RAPIER.init();
function trial(lo, hi) {
  const w = new RAPIER.World({ x: 0, y: 0, z: 0 });
  const p = w.createRigidBody(RAPIER.RigidBodyDesc.fixed());
  w.createCollider(RAPIER.ColliderDesc.ball(0.1), p);
  const a = 0.5, q = { x: Math.sin(a / 2), y: 0, z: 0, w: Math.cos(a / 2) };
  const c = w.createRigidBody(RAPIER.RigidBodyDesc.dynamic().setRotation(q));
  w.createCollider(RAPIER.ColliderDesc.ball(0.1), c);
  const j = w.createImpulseJoint(RAPIER.JointData.revolute({ x: 0, y: 0, z: 0 }, { x: 0, y: 0, z: 0 }, { x: 1, y: 0, z: 0 }), p, c, true);
  j.setLimits(lo, hi);
  for (let i = 0; i < 120; i++) w.step();
  const r = c.rotation(); return (2 * Math.atan2(r.x, r.w)).toFixed(3);
}
console.log('child at +0.5; limits [0.4,0.6] ->', trial(0.4, 0.6), ' limits [-0.6,-0.4] ->', trial(-0.6, -0.4), ' limits [-0.1,0.1] ->', trial(-0.1, 0.1));
