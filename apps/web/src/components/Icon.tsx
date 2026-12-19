import {
  Activity, BarChart3, BatteryCharging, BookMarked, BookOpen, Building2, ClipboardCheck, Cpu, Database, Droplets, FileText, GitBranch, GraduationCap,
  HardHat, History, Landmark, Layers, LayoutDashboard, Leaf, LifeBuoy, Lock, Map, MessagesSquare, Mountain, Network, Pickaxe, Rocket, Scale, Share2,
  ShieldAlert, ShieldCheck, Ship, Siren, TrendingUp, Waves, Waypoints, Zap, Circle, type LucideIcon,
} from "lucide-react";

const ICONS: Record<string, LucideIcon> = {
  Activity, BarChart3, BatteryCharging, BookMarked, BookOpen, Building2, ClipboardCheck, Cpu, Database, Droplets, FileText, GitBranch, GraduationCap,
  HardHat, History, Landmark, Layers, LayoutDashboard, Leaf, LifeBuoy, Lock, Map, MessagesSquare, Mountain, Network, Pickaxe, Rocket, Scale, Share2,
  ShieldAlert, ShieldCheck, Ship, Siren, TrendingUp, Waves, Waypoints, Zap,
};

export function Icon({ name, size = 16, className }: { name: string; size?: number; className?: string }) {
  const C = ICONS[name] ?? Circle;
  return <C size={size} className={className} aria-hidden />;
}
