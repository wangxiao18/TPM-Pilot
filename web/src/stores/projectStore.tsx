import { createContext, useContext, useState, useEffect, useCallback, type ReactNode } from 'react';
import { scheduleApi } from '../services/api';

interface ScheduleInfo {
  id: string;
  name: string;
  project_type: string;
  product_line: string;
  product_model: string;
  deadline: string;
  status: string;
}

interface ProjectContextType {
  schedules: ScheduleInfo[];
  currentScheduleId: string | null;
  currentSchedule: ScheduleInfo | null;
  loading: boolean;
  switchSchedule: (id: string) => void;
  refresh: () => void;
}

const ProjectContext = createContext<ProjectContextType>({
  schedules: [],
  currentScheduleId: null,
  currentSchedule: null,
  loading: false,
  switchSchedule: () => {},
  refresh: () => {},
});

export const ProjectProvider = ({ children }: { children: ReactNode }) => {
  const [schedules, setSchedules] = useState<ScheduleInfo[]>([]);
  const [currentScheduleId, setCurrentScheduleId] = useState<string | null>(
    () => localStorage.getItem('currentScheduleId'),
  );
  const [loading, setLoading] = useState(false);

  const fetchSchedules = useCallback(async () => {
    setLoading(true);
    try {
      const data = await scheduleApi.list();
      const list: ScheduleInfo[] = Array.isArray(data) ? data : [];
      setSchedules(list);
      // Auto-select first if none selected
      if (!currentScheduleId && list.length > 0) {
        setCurrentScheduleId(list[0].id);
        localStorage.setItem('currentScheduleId', list[0].id);
      }
    } catch {
      // API unavailable - keep existing state
    } finally {
      setLoading(false);
    }
  }, [currentScheduleId]);

  useEffect(() => {
    fetchSchedules();
  }, [fetchSchedules]);

  const switchSchedule = (id: string) => {
    setCurrentScheduleId(id);
    localStorage.setItem('currentScheduleId', id);
  };

  const currentSchedule = schedules.find((s) => s.id === currentScheduleId) ?? null;

  return (
    <ProjectContext.Provider
      value={{ schedules, currentScheduleId, currentSchedule, loading, switchSchedule, refresh: fetchSchedules }}
    >
      {children}
    </ProjectContext.Provider>
  );
};

export const useProject = () => useContext(ProjectContext);
