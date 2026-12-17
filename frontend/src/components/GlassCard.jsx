import React from 'react';
import { motion } from 'framer-motion';

export default function GlassCard({ children, className = '', hover = true }) {
  return (
    <motion.div
      whileHover={hover ? { y: -3, boxShadow: '0 12px 32px rgba(124, 58, 237, 0.22)' } : undefined}
      transition={{ duration: 0.2 }}
      className={`rounded-2xl bg-white/5 backdrop-blur-md border border-white/10 shadow-[0_0_24px_rgba(124,58,237,0.08)] ${className}`}
    >
      {children}
    </motion.div>
  );
}
