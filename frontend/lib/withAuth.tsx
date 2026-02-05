'use client';

import { useEffect, useState } from 'react';
import { useRouter } from 'next/navigation';
import { authClient } from './auth';

interface WithAuthProps {
  children: React.ReactNode;
}

export default function withAuth({ children }: WithAuthProps) {
  const [isAuthorized, setIsAuthorized] = useState<boolean | null>(null); // null means loading
  const router = useRouter();

  useEffect(() => {
    const checkAuth = async () => {
      try {
        const isAuthenticated = await authClient.isAuthenticatedUser();
        if (isAuthenticated) {
          setIsAuthorized(true);
        } else {
          setIsAuthorized(false);
          router.push('/login');
        }
      } catch (error) {
        console.error('Error checking authentication:', error);
        setIsAuthorized(false);
        router.push('/login');
      }
    };

    checkAuth();
  }, [router]);

  if (isAuthorized === null) {
    // Loading state
    return (
      <div className="min-h-screen flex items-center justify-center bg-gray-900 py-12">
        <div className="max-w-4xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="flex justify-center items-center h-64">
            <div className="inline-block animate-spin rounded-full h-12 w-12 border-t-2 border-b-2 border-cyan-500"></div>
          </div>
        </div>
      </div>
    );
  }

  if (isAuthorized === false) {
    // Redirect happens in useEffect, but we return null to prevent rendering
    return null;
  }

  return <>{children}</>;
}