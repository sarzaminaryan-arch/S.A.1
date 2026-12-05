"use client";
import { useEffect, useRef, type ReactNode } from "react";
import { ArrowLeft, BookOpen, BriefcaseBusiness, Bus, Check, ChevronLeft, Clapperboard, GraduationCap, Heart, HeartPulse, House, Leaf, MessageCircle, Monitor, Palette, Plane, ShoppingBag, Sun, Users, Utensils, X } from "lucide-react";

export function BrandMark({ small = false }: { small?: boolean }) {
  return <span className={`brand-mark ${small ? "small" : ""}`} aria-hidden="true"><span/><span/><BookOpen size={small ? 20 : 25} strokeWidth={2.1}/></span>;
}
export function TopicIcon({ icon, color, small = false }: { icon: string; color: string; small?: boolean }) {
  const icons: Record<string, typeof Plane> = { messages: MessageCircle, plane: Plane, food: Utensils, shopping: ShoppingBag, work: BriefcaseBusiness, sun: Sun, users: Users, health: HeartPulse, education: GraduationCap, home: House, bus: Bus, film: Clapperboard, tech: Monitor, leaf: Leaf, art: Palette, heart: Heart };
  const Icon = icons[icon] || BookOpen;
  return <span className={`topic-icon ${color} ${small ? "small" : ""}`}><Icon size={small ? 20 : 26} strokeWidth={1.7}/><i/></span>;
}
export function ProgressBar({ value, className = "" }: { value: number; className?: string }) {
  return <div className={`progress-track ${className}`} role="progressbar" aria-valuenow={Math.round(value)} aria-valuemin={0} aria-valuemax={100}><span style={{ width: `${Math.min(100, Math.max(0, value))}%` }}/></div>;
}
export function Modal({ children, onClose, title, className = "" }: { children: ReactNode; onClose: () => void; title: string; className?: string }) {
  const ref = useRef<HTMLDivElement>(null); const closeRef = useRef(onClose);
  useEffect(() => { closeRef.current = onClose; }, [onClose]);
  useEffect(() => {
    const previous = document.activeElement as HTMLElement | null; const overflow = document.body.style.overflow;
    document.body.style.overflow = "hidden"; ref.current?.focus();
    const handler = (e: KeyboardEvent) => {
      if (e.key === "Escape") closeRef.current();
      if (e.key === "Tab") {
        const items = ref.current?.querySelectorAll<HTMLElement>('button:not([disabled]), input, select, textarea, a[href], [tabindex="0"]');
        if (!items?.length) return;
        const first = items[0], last = items[items.length - 1];
        if (e.shiftKey && (document.activeElement === first || document.activeElement === ref.current)) { e.preventDefault(); last.focus(); }
        else if (!e.shiftKey && (document.activeElement === last || document.activeElement === ref.current)) { e.preventDefault(); first.focus(); }
      }
    };
    document.addEventListener("keydown", handler);
    return () => { document.removeEventListener("keydown", handler); document.body.style.overflow = overflow; previous?.focus(); };
  }, []);
  return <div className="modal-backdrop" onMouseDown={(e) => { if (e.target === e.currentTarget) onClose(); }}><div ref={ref} className={`modal ${className}`} role="dialog" aria-modal="true" aria-label={title} tabIndex={-1}><div className="modal-heading"><div><span className="eyebrow">EN-laxpartem</span><h2>{title}</h2></div><button className="icon-button" aria-label="بستن" onClick={onClose}><X size={21}/></button></div>{children}</div></div>;
}
export function EmptyState({ icon, title, description, action, onAction }: { icon: ReactNode; title: string; description: string; action?: string; onAction?: () => void }) {
  return <div className="empty-state"><span className="empty-icon">{icon}</span><h3>{title}</h3><p>{description}</p>{action && <button className="primary-button" onClick={onAction}>{action}<ArrowLeft size={17}/></button>}</div>;
}
export function CheckBadge({ children }: { children: ReactNode }) { return <span className="check-badge"><Check size={13}/>{children}</span>; }
export function TextLink({ children, onClick }: { children: ReactNode; onClick: () => void }) { return <button className="text-link" onClick={onClick}>{children}<ChevronLeft size={15}/></button>; }
