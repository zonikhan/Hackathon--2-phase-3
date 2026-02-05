'use client';

import { ReactNode } from 'react';
import withAuth from '@/lib/withAuth';

export default function AuthenticatedLayout({
  children,
}: {
  children: ReactNode;
}) {
  return withAuth({ children });
}