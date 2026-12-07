export type AppUser = {
  id: number;
  username: string;
  email: string;
  first_name: string;
  last_name: string;
  job_title: string;
  role: { code: string; name: string } | null;
  permissions: string[];
  employee_id: number | null;
  is_active: boolean;
  must_change_password: boolean;
  profile_image_url: string | null;
  preferences?: UserPreferences;
};

export type UserPreferences = {
  language: string;
  timezone: string;
  in_app_notifications: boolean;
  email_notifications: boolean;
  weekly_digest: boolean;
};

export type Employee = {
  id: number;
  employee_number: string;
  first_name: string;
  last_name: string;
  preferred_name: string;
  full_name: string;
  profile_image_url?: string | null;
  work_email: string;
  personal_email?: string | null;
  phone?: string | null;
  date_of_birth?: string | null;
  address?: string | null;
  emergency_contact_name?: string | null;
  emergency_contact_phone?: string | null;
  job_title: string;
  department: number;
  department_name: string;
  team_name?: string | null;
  team?: { id: number; name: string; department: number; membership_role: string | null } | null;
  manager?: number | null;
  manager_name?: string | null;
  employment_type: string;
  status: string;
  work_arrangement: string;
  location: string;
  hire_date: string;
  end_date?: string | null;
  employments?: Employment[];
  sensitive_visible?: boolean;
};

export type Employment = {
  id: number;
  job_title: string;
  department: number;
  department_name: string;
  employment_type: string;
  status: string;
  start_date: string;
  end_date: string | null;
  manager: number | null;
};

export type DashboardData = {
  prototype: boolean;
  employee_count: number;
  open_roles: number;
  pending_leave: number;
  departments: number;
  status_distribution: { status: string; count: number }[];
  department_distribution: { department: string; count: number }[];
  recent_activity: {
    id: number;
    action: string;
    summary: string;
    created_at: string;
  }[];
};

export type Department = {
  id: number;
  organisation: number;
  name: string;
  code: string;
  description: string;
  parent: number | null;
  manager: number | null;
  manager_name: string | null;
  status: string;
  headcount: number;
};

export type Team = {
  id: number;
  department: number;
  department_name: string;
  name: string;
  code: string;
  status: string;
  lead: string | null;
  member_count: number;
  memberships: {
    id: number;
    employee: number;
    employee_name: string;
    employee_number: string;
    membership_role: string;
    status: string;
    effective_from: string;
    effective_to: string | null;
  }[];
};

export type AttendanceRecord = {
  id: number;
  employee: number;
  employee_name: string;
  date: string;
  check_in: string | null;
  check_out: string | null;
  work_arrangement: string;
  status: string;
  notes: string;
  worked_minutes: number | null;
  breaks: { id: number; start: string; end: string | null; break_type: string }[];
};

export type LeaveRequest = {
  id: number;
  employee: number;
  employee_name: string;
  leave_type: number;
  leave_type_name: string;
  start_date: string;
  end_date: string;
  days: string;
  reason: string;
  status: string;
  approver_name: string | null;
  decision_reason: string;
  cancellation_reason: string;
  submitted_at: string;
};

export type TaskRecord = {
  id: number;
  title: string;
  description: string;
  assignee: number | null;
  assignee_name: string | null;
  department: number | null;
  department_name: string | null;
  status: string;
  priority: string;
  due_date: string | null;
  completed_at: string | null;
  comments: { id: number; author_name: string; content: string; created_at: string }[];
  status_history: { id: number; from_status: string; to_status: string; actor_name: string; created_at: string }[];
};

export type NotificationRecord = {
  id: number;
  title: string;
  message: string;
  link: string;
  is_read: boolean;
  created_at: string;
};
