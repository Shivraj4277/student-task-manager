create database student_task_manager;

use student_task_manager;

create table students(student_id int primary key auto_increment,first_name varchar(100),last_name varchar(100),gender varchar(20),mobile_no bigint,email varchar(50),cource_name varchar(100),admission_date date);

INSERT into students(first_name,last_name,gender,mobile_no,email,cource_name,admission_date) values("Rahul","Patil","Male",9877775645,"rahul123@gmail.com","Python",curdate());

INSERT into students(first_name,last_name,gender,mobile_no,email,cource_name,admission_date) values("Raj","Patil","Male",9877775645,"Raj123@gmail.com","Java",curdate());

INSERT into students(first_name,last_name,gender,mobile_no,email,cource_name,admission_date) values("Shreevastavi","Patel","Female",9877775647,"Shreevastavi123@gmail.com","C++",curdate());

select * from students;

create table attendance(attendance_id int primary key auto_increment, student_id int, attendance_date date,attendance_status varchar(20), remark text, foreign key(student_id)references students(student_id));


create table tasks(task_id int primary key AUTO_INCREMENT, task_name varchar(100) not null, due_date date, maximum_marks int not null default 100, task_description text );

CREATE TABLE student_tasks(student_task_id INT PRIMARY KEY AUTO_INCREMENT,student_id INT,task_id INT,marks_obtained INT,submission_date DATE,submission_status VARCHAR(50),remarks text,FOREIGN KEY (student_id)REFERENCES students(student_id),FOREIGN KEY (task_id)REFERENCES tasks(task_id));

create table users(user_id int primary key AUTO_INCREMENT , username varchar(100), password varchar(100),full_name varchar(200));


