'use client';

import { useState, useEffect, useCallback } from 'react';
import { setApiKey, hasApiKey, clearApiKey } from '@/lib/api/client';

export function useAuth() {
  const [isAuthenticated, setIsAuthenticated] = useState(false);
  const [isLoading, setIsLoading] = useState(true);

  useEffect(() => {
    setIsAuthenticated(hasApiKey());
    setIsLoading(false);
  }, []);

  const login = useCallback((key: string) => {
    setApiKey(key);
    setIsAuthenticated(true);
  }, []);

  const logout = useCallback(() => {
    clearApiKey();
    setIsAuthenticated(false);
  }, []);

  return { isAuthenticated, isLoading, login, logout };
}
