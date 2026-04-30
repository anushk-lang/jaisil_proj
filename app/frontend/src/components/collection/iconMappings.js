import {
  Anchor, PanelTop, Drill, Scan, Grip, Move, CircleDot, MinusSquare, Table2, Magnet, Square,
  Lightbulb, Lamp, LampCeiling, LampFloor, LampWallDown, Maximize2, Zap, Grid2x2, TreePine,
  Droplets, Mountain, Sun, CircuitBoard, Box, Sparkles, Shapes, Warehouse,
  Building2, ShoppingBag, Hotel, GraduationCap, HeartPulse, House, Sprout, Frame, Home
} from 'lucide-react';

export function getMountingIcon(mountingSlug, mountingName) {
  const s = mountingSlug?.toLowerCase() || '';
  const n = mountingName?.toLowerCase() || '';
  if (s.includes('recessed') || n.includes('recessed')) return CircleDot;
  if (s.includes('surface') || n.includes('surface')) return Square;
  if (s.includes('suspended') || s.includes('pendant') || n.includes('suspended') || n.includes('pendant')) return Grip;
  if (s.includes('track') || n.includes('track')) return Move;
  if (s.includes('wall') || n.includes('wall')) return PanelTop;
  if (s.includes('bracket') || n.includes('bracket')) return Drill;
  if (s.includes('floor') || n.includes('floor')) return MinusSquare;
  if (s.includes('desk') || s.includes('table') || n.includes('desk') || n.includes('table')) return Table2;
  if (s.includes('magnetic') || n.includes('magnetic')) return Magnet;
  if (s.includes('shelf') || n.includes('shelf')) return Scan;
  return Anchor;
}

export function getCategoryIcon(categorySlug, categoryName) {
  const s = categorySlug?.toLowerCase() || '';
  const n = categoryName?.toLowerCase() || '';
  if (s.includes('pendant') || s.includes('suspended') || s.includes('suspension') || n.includes('pendant') || n.includes('suspended')) return Lamp;
  if (s.includes('downlight') || s.includes('down-light') || s.includes('ceiling')) return LampCeiling;
  if (s.includes('floor') || n.includes('floor')) return LampFloor;
  if (s.includes('wall') || n.includes('wall')) return LampWallDown;
  if (s.includes('track') || s.includes('spot')) return Zap;
  if (s.includes('linear') || s.includes('strip')) return Maximize2;
  if (s.includes('panel') || s.includes('troffer')) return Grid2x2;
  if (s.includes('modular') || s.includes('magnetic')) return Magnet;
  if (s.includes('picture') || n.includes('picture')) return Frame;
  if (s.includes('garden') || n.includes('garden')) return TreePine;
  if (s.includes('bollard') || s.includes('post')) return LampFloor;
  if (s.includes('flood') || s.includes('area')) return Sun;
  if (s.includes('inground') || s.includes('in-ground') || s.includes('ground')) return CircleDot;
  if (s.includes('underwater') || s.includes('pool')) return Droplets;
  if (s.includes('street') || s.includes('roadway')) return LampFloor;
  if (s.includes('highbay') || s.includes('high-bay')) return Mountain;
  if (s.includes('industrial')) return Warehouse;
  if (s.includes('chandelier') || s.includes('decorative')) return Sparkles;
  if (s.includes('table-lamp') || s.includes('desk-lamp')) return Table2;
  if (s.includes('lightbox') || s.includes('accessory')) return Box;
  if (s.includes('driver') || s.includes('control') || s.includes('dimmer')) return CircuitBoard;
  if (s.includes('pixel') || s.includes('dot')) return Grid2x2;
  if (n.includes('light') && !s) return Lightbulb;
  return Shapes;
}

export function getApplicationIcon(appSlug, appName) {
  const s = appSlug?.toLowerCase() || '';
  const n = appName?.toLowerCase() || '';
  if (s.includes('office') || n.includes('office')) return Building2;
  if (s.includes('retail') || n.includes('retail') || n.includes('shop')) return ShoppingBag;
  if (s.includes('hospitality') || n.includes('hotel') || n.includes('restaurant')) return Hotel;
  if (s.includes('education') || n.includes('school') || n.includes('university')) return GraduationCap;
  if (s.includes('healthcare') || n.includes('hospital') || n.includes('medical')) return HeartPulse;
  if (s.includes('residential') || n.includes('home') || n.includes('villa') || n.includes('apartment')) return House;
  if (s.includes('industrial') || n.includes('warehouse') || n.includes('factory') || n.includes('manufacturing')) return Warehouse;
  if (s.includes('outdoor') || n.includes('landscape') || n.includes('exterior') || n.includes('garden')) return Sprout;
  if (s.includes('museum') || s.includes('gallery') || n.includes('art')) return Frame;
  return Home;
}
