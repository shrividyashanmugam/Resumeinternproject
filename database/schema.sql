-- HireMind AI - MySQL Database Schema
-- Run: mysql -u root -p < database/schema.sql

CREATE DATABASE IF NOT EXISTS hiremind_ai
  CHARACTER SET utf8mb4
  COLLATE utf8mb4_unicode_ci;

USE hiremind_ai;

CREATE TABLE IF NOT EXISTS users (
  id INT AUTO_INCREMENT PRIMARY KEY,
  email VARCHAR(255) NOT NULL UNIQUE,
  password_hash VARCHAR(255) NOT NULL,
  full_name VARCHAR(255) NOT NULL,
  phone VARCHAR(50),
  location VARCHAR(255),
  role ENUM('seeker', 'recruiter') NOT NULL DEFAULT 'seeker',
  candidate_type ENUM('fresher', 'experienced', 'intern') NULL,
  company_name VARCHAR(255) NULL,
  designation VARCHAR(255) NULL,
  experience_years INT NULL,
  qualification VARCHAR(255) NULL,
  institute VARCHAR(255) NULL,
  completion_year INT NULL,
  linkedin_url VARCHAR(500) NULL,
  github_url VARCHAR(500) NULL,
  portfolio_url VARCHAR(500) NULL,
  profile_photo VARCHAR(500) NULL,
  skills TEXT NULL,
  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
  updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS jobs (
  id INT AUTO_INCREMENT PRIMARY KEY,
  recruiter_id INT NOT NULL,
  company_name VARCHAR(255) NOT NULL,
  job_title VARCHAR(255) NOT NULL,
  experience_level ENUM('Fresher', 'Experienced', 'Intern') NOT NULL,
  experience_required VARCHAR(100),
  location VARCHAR(255) NOT NULL,
  salary_range VARCHAR(100),
  required_skills TEXT NOT NULL,
  description TEXT NOT NULL,
  job_type ENUM('fresher', 'experienced', 'intern') NOT NULL,
  is_active BOOLEAN DEFAULT TRUE,
  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
  FOREIGN KEY (recruiter_id) REFERENCES users(id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS resumes (
  id INT AUTO_INCREMENT PRIMARY KEY,
  user_id INT NOT NULL,
  file_name VARCHAR(255) NOT NULL,
  file_path VARCHAR(500) NOT NULL,
  parsed_text LONGTEXT NULL,
  extracted_skills TEXT NULL,
  is_ats_ready BOOLEAN DEFAULT FALSE,
  last_updated TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
  FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS applications (
  id INT AUTO_INCREMENT PRIMARY KEY,
  job_id INT NOT NULL,
  seeker_id INT NOT NULL,
  resume_id INT NULL,
  full_name VARCHAR(255) NOT NULL,
  email VARCHAR(255) NOT NULL,
  phone VARCHAR(50),
  location VARCHAR(255),
  ats_score DECIMAL(5,2) DEFAULT 0,
  skill_fit_score DECIMAL(5,2) DEFAULT 0,
  matched_skills TEXT NULL,
  missing_skills TEXT NULL,
  status ENUM('pending', 'under_review', 'shortlisted', 'rejected') DEFAULT 'pending',
  applied_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
  FOREIGN KEY (job_id) REFERENCES jobs(id) ON DELETE CASCADE,
  FOREIGN KEY (seeker_id) REFERENCES users(id) ON DELETE CASCADE,
  FOREIGN KEY (resume_id) REFERENCES resumes(id) ON DELETE SET NULL,
  UNIQUE KEY unique_application (job_id, seeker_id)
);

CREATE TABLE IF NOT EXISTS ats_analyses (
  id INT AUTO_INCREMENT PRIMARY KEY,
  user_id INT NOT NULL,
  job_id INT NULL,
  resume_id INT NULL,
  job_description TEXT,
  ats_score DECIMAL(5,2) NOT NULL,
  keyword_score DECIMAL(5,2),
  format_score DECIMAL(5,2),
  experience_score DECIMAL(5,2),
  skills_score DECIMAL(5,2),
  matched_keywords TEXT,
  missing_keywords TEXT,
  strengths TEXT,
  weaknesses TEXT,
  recommendations TEXT,
  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
  FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS blog_posts (
  id INT AUTO_INCREMENT PRIMARY KEY,
  author_id INT NOT NULL,
  title VARCHAR(500) NOT NULL,
  category VARCHAR(100) NOT NULL,
  content TEXT NOT NULL,
  excerpt TEXT,
  likes_count INT DEFAULT 0,
  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
  FOREIGN KEY (author_id) REFERENCES users(id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS blog_likes (
  id INT AUTO_INCREMENT PRIMARY KEY,
  post_id INT NOT NULL,
  user_id INT NOT NULL,
  UNIQUE KEY unique_like (post_id, user_id),
  FOREIGN KEY (post_id) REFERENCES blog_posts(id) ON DELETE CASCADE,
  FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
);

CREATE INDEX idx_jobs_recruiter ON jobs(recruiter_id);
CREATE INDEX idx_jobs_active ON jobs(is_active);
CREATE INDEX idx_applications_job ON applications(job_id);
CREATE INDEX idx_applications_seeker ON applications(seeker_id);
CREATE INDEX idx_applications_ats ON applications(ats_score DESC);
