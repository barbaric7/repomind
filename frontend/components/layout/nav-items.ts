import {
  AlertTriangle,
  BookOpen,
  Boxes,
  Code2,
  FileCode2,
  FolderTree,
  GitBranch,
  LayoutDashboard,
  MessageSquare,
  Network,
  Workflow,
  type LucideIcon,
} from "lucide-react";

export interface NavItem {
  label: string;
  icon: LucideIcon;
  href: string;
  enabled: boolean;
}

export const NAV_ITEMS: NavItem[] = [
  { label: "Dashboard", icon: LayoutDashboard, href: "/", enabled: true },
  { label: "Repository Tree", icon: FolderTree, href: "/tree", enabled: false },
  { label: "File Explorer", icon: FileCode2, href: "/files", enabled: false },
  { label: "Code Viewer", icon: Code2, href: "/code", enabled: false },
  {
    label: "Dependency Graph",
    icon: GitBranch,
    href: "/dependencies",
    enabled: false,
  },
  { label: "Call Graph", icon: Workflow, href: "/call-graph", enabled: false },
  {
    label: "Knowledge Graph",
    icon: Network,
    href: "/knowledge-graph",
    enabled: false,
  },
  {
    label: "Technical Debt",
    icon: AlertTriangle,
    href: "/technical-debt",
    enabled: false,
  },
  { label: "AI Chat", icon: MessageSquare, href: "/chat", enabled: false },
  { label: "Documentation", icon: BookOpen, href: "/docs", enabled: false },
  { label: "Architecture", icon: Boxes, href: "/architecture", enabled: false },
];
