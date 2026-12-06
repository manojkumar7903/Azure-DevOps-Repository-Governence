import { useCallback, useEffect, useRef, useState } from 'react';

export function useApi<T>(loader: () => Promise<T>) {
  const [data, setData] = useState<T>();
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string>();
  const loaderRef = useRef(loader);
  const controllerRef = useRef<AbortController>();
  loaderRef.current = loader;

  const execute = useCallback(async () => {
    controllerRef.current?.abort();
    const controller = new AbortController();
    controllerRef.current = controller;
    setLoading(true);
    setError(undefined);
    try {
      const value = await loaderRef.current();
      if (!controller.signal.aborted) setData(value);
    } catch (err) {
      if (!controller.signal.aborted) {
        setError(err instanceof Error ? err.message : 'Unexpected API error');
      }
    } finally {
      if (!controller.signal.aborted) setLoading(false);
    }
  }, []);

  useEffect(() => {
    void execute();
    return () => controllerRef.current?.abort();
  }, [execute]);

  const reload = useCallback(() => execute(), [execute]);
  return { data, loading, error, reload };
}
