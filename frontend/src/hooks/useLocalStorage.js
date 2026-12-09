import { useState, useCallback } from 'react';

/**
 * Hook reutilizável para sincronizar estado React com o localStorage.
 */
export function useLocalStorage(storageKey, initialValue) {
  const [storedValue, setStoredValue] = useState(() => {
    try {
      const rawItem = window.localStorage.getItem(storageKey);
      if (rawItem !== null) {
        return JSON.parse(rawItem);
      }
      const resolvedInitial =
        typeof initialValue === 'function' ? initialValue() : initialValue;
      window.localStorage.setItem(storageKey, JSON.stringify(resolvedInitial));
      return resolvedInitial;
    } catch (error) {
      console.warn(`Erro ao ler chave "${storageKey}" do localStorage:`, error);
      return typeof initialValue === 'function' ? initialValue() : initialValue;
    }
  });

  const setValue = useCallback(
    (valueOrUpdater) => {
      setStoredValue((prev) => {
        const nextValue =
          typeof valueOrUpdater === 'function' ? valueOrUpdater(prev) : valueOrUpdater;
        try {
          window.localStorage.setItem(storageKey, JSON.stringify(nextValue));
        } catch (error) {
          console.warn(`Erro ao salvar chave "${storageKey}" no localStorage:`, error);
        }
        return nextValue;
      });
    },
    [storageKey]
  );

  return [storedValue, setValue];
}
