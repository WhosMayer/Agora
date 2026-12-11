/*M!999999\- enable the sandbox mode */ 
-- MariaDB dump 10.19  Distrib 10.11.20-MariaDB, for Win64 (AMD64)
--
-- Host: 127.0.0.1    Database: agora_db
-- ------------------------------------------------------
-- Server version	10.11.20-MariaDB

/*!40101 SET @OLD_CHARACTER_SET_CLIENT=@@CHARACTER_SET_CLIENT */;
/*!40101 SET @OLD_CHARACTER_SET_RESULTS=@@CHARACTER_SET_RESULTS */;
/*!40101 SET @OLD_COLLATION_CONNECTION=@@COLLATION_CONNECTION */;
/*!40101 SET NAMES utf8mb4 */;
/*!40103 SET @OLD_TIME_ZONE=@@TIME_ZONE */;
/*!40103 SET TIME_ZONE='+00:00' */;
/*!40014 SET @OLD_UNIQUE_CHECKS=@@UNIQUE_CHECKS, UNIQUE_CHECKS=0 */;
/*!40014 SET @OLD_FOREIGN_KEY_CHECKS=@@FOREIGN_KEY_CHECKS, FOREIGN_KEY_CHECKS=0 */;
/*!40101 SET @OLD_SQL_MODE=@@SQL_MODE, SQL_MODE='NO_AUTO_VALUE_ON_ZERO' */;
/*!40111 SET @OLD_SQL_NOTES=@@SQL_NOTES, SQL_NOTES=0 */;

--
-- Current Database: `agora_db`
--

CREATE DATABASE /*!32312 IF NOT EXISTS*/ `agora_db` /*!40100 DEFAULT CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci */;

USE `agora_db`;

--
-- Table structure for table `auth_group`
--

DROP TABLE IF EXISTS `auth_group`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8mb4 */;
CREATE TABLE `auth_group` (
  `id` int(11) NOT NULL AUTO_INCREMENT,
  `name` varchar(150) NOT NULL,
  PRIMARY KEY (`id`),
  UNIQUE KEY `name` (`name`)
) ENGINE=InnoDB AUTO_INCREMENT=8 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `auth_group`
--

LOCK TABLES `auth_group` WRITE;
/*!40000 ALTER TABLE `auth_group` DISABLE KEYS */;
INSERT INTO `auth_group` VALUES
(1,'Administrador académico'),
(5,'Administrador logístico'),
(2,'Coordinador académico'),
(3,'Diseñador curricular'),
(7,'Docente'),
(4,'Jefe de departamento'),
(6,'Programador académico');
/*!40000 ALTER TABLE `auth_group` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `auth_group_permissions`
--

DROP TABLE IF EXISTS `auth_group_permissions`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8mb4 */;
CREATE TABLE `auth_group_permissions` (
  `id` bigint(20) NOT NULL AUTO_INCREMENT,
  `group_id` int(11) NOT NULL,
  `permission_id` int(11) NOT NULL,
  PRIMARY KEY (`id`),
  UNIQUE KEY `auth_group_permissions_group_id_permission_id_0cd325b0_uniq` (`group_id`,`permission_id`),
  KEY `auth_group_permissio_permission_id_84c5c92e_fk_auth_perm` (`permission_id`),
  CONSTRAINT `auth_group_permissio_permission_id_84c5c92e_fk_auth_perm` FOREIGN KEY (`permission_id`) REFERENCES `auth_permission` (`id`),
  CONSTRAINT `auth_group_permissions_group_id_b120cbf9_fk_auth_group_id` FOREIGN KEY (`group_id`) REFERENCES `auth_group` (`id`)
) ENGINE=InnoDB AUTO_INCREMENT=57 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `auth_group_permissions`
--

LOCK TABLES `auth_group_permissions` WRITE;
/*!40000 ALTER TABLE `auth_group_permissions` DISABLE KEYS */;
INSERT INTO `auth_group_permissions` VALUES
(1,1,12),
(2,1,16),
(3,1,25),
(4,1,26),
(5,1,27),
(6,1,28),
(7,1,29),
(8,1,30),
(9,1,31),
(10,1,32),
(11,1,33),
(12,1,34),
(13,1,35),
(14,1,36),
(15,1,37),
(16,1,38),
(17,1,39),
(18,1,40),
(19,1,41),
(20,1,42),
(21,1,43),
(30,2,28),
(31,2,29),
(32,2,30),
(22,2,32),
(23,2,36),
(24,2,37),
(25,2,38),
(26,2,39),
(27,2,40),
(28,2,41),
(29,2,42),
(35,3,25),
(36,3,26),
(37,3,28),
(33,3,40),
(34,3,41),
(41,4,32),
(38,4,40),
(39,4,41),
(40,4,42),
(42,5,33),
(43,5,34),
(44,5,36),
(45,5,40),
(46,5,41),
(55,6,28),
(47,6,32),
(48,6,36),
(49,6,37),
(50,6,38),
(51,6,39),
(52,6,40),
(53,6,41),
(54,6,42),
(56,7,40);
/*!40000 ALTER TABLE `auth_group_permissions` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `auth_permission`
--

DROP TABLE IF EXISTS `auth_permission`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8mb4 */;
CREATE TABLE `auth_permission` (
  `id` int(11) NOT NULL AUTO_INCREMENT,
  `name` varchar(255) NOT NULL,
  `content_type_id` int(11) NOT NULL,
  `codename` varchar(100) NOT NULL,
  PRIMARY KEY (`id`),
  UNIQUE KEY `auth_permission_content_type_id_codename_01ab375a_uniq` (`content_type_id`,`codename`),
  CONSTRAINT `auth_permission_content_type_id_2f476e4b_fk_django_co` FOREIGN KEY (`content_type_id`) REFERENCES `django_content_type` (`id`)
) ENGINE=InnoDB AUTO_INCREMENT=44 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `auth_permission`
--

LOCK TABLES `auth_permission` WRITE;
/*!40000 ALTER TABLE `auth_permission` DISABLE KEYS */;
INSERT INTO `auth_permission` VALUES
(1,'Can add log entry',1,'add_logentry'),
(2,'Can change log entry',1,'change_logentry'),
(3,'Can delete log entry',1,'delete_logentry'),
(4,'Can view log entry',1,'view_logentry'),
(5,'Can add permission',2,'add_permission'),
(6,'Can change permission',2,'change_permission'),
(7,'Can delete permission',2,'delete_permission'),
(8,'Can view permission',2,'view_permission'),
(9,'Can add group',3,'add_group'),
(10,'Can change group',3,'change_group'),
(11,'Can delete group',3,'delete_group'),
(12,'Can view group',3,'view_group'),
(13,'Can add user',4,'add_user'),
(14,'Can change user',4,'change_user'),
(15,'Can delete user',4,'delete_user'),
(16,'Can view user',4,'view_user'),
(17,'Can add content type',5,'add_contenttype'),
(18,'Can change content type',5,'change_contenttype'),
(19,'Can delete content type',5,'delete_contenttype'),
(20,'Can view content type',5,'view_contenttype'),
(21,'Can add session',6,'add_session'),
(22,'Can change session',6,'change_session'),
(23,'Can delete session',6,'delete_session'),
(24,'Can view session',6,'view_session'),
(25,'Can add ficha',7,'add_cohort'),
(26,'Can change ficha',7,'change_cohort'),
(27,'Can delete ficha',7,'delete_cohort'),
(28,'Can view ficha',7,'view_cohort'),
(29,'Can add docente',8,'add_instructor'),
(30,'Can change docente',8,'change_instructor'),
(31,'Can delete docente',8,'delete_instructor'),
(32,'Can view docente',8,'view_instructor'),
(33,'Can add ambiente',9,'add_room'),
(34,'Can change ambiente',9,'change_room'),
(35,'Can delete ambiente',9,'delete_room'),
(36,'Can view ambiente',9,'view_room'),
(37,'Can add sesión académica',10,'add_academicsession'),
(38,'Can change sesión académica',10,'change_academicsession'),
(39,'Can delete sesión académica',10,'delete_academicsession'),
(40,'Can view sesión académica',10,'view_academicsession'),
(41,'Puede ver la programación de todos los docentes',10,'ver_toda_programacion'),
(42,'Puede ver y exportar la carga horaria',10,'ver_carga_horaria'),
(43,'Puede asignar roles a los usuarios',10,'gestionar_roles');
/*!40000 ALTER TABLE `auth_permission` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `auth_user`
--

DROP TABLE IF EXISTS `auth_user`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8mb4 */;
CREATE TABLE `auth_user` (
  `id` int(11) NOT NULL AUTO_INCREMENT,
  `password` varchar(128) NOT NULL,
  `last_login` datetime(6) DEFAULT NULL,
  `is_superuser` tinyint(1) NOT NULL,
  `username` varchar(150) NOT NULL,
  `first_name` varchar(150) NOT NULL,
  `last_name` varchar(150) NOT NULL,
  `email` varchar(254) NOT NULL,
  `is_staff` tinyint(1) NOT NULL,
  `is_active` tinyint(1) NOT NULL,
  `date_joined` datetime(6) NOT NULL,
  PRIMARY KEY (`id`),
  UNIQUE KEY `username` (`username`)
) ENGINE=InnoDB AUTO_INCREMENT=12 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `auth_user`
--

LOCK TABLES `auth_user` WRITE;
/*!40000 ALTER TABLE `auth_user` DISABLE KEYS */;
INSERT INTO `auth_user` VALUES
(1,'pbkdf2_sha256$1000000$xTiOjrcEzwrTW5GEvdziCE$VvCEPS+yhcEGg7mv+ZgYFh7DGIbQDEggWvAfR0TypWQ=','2026-12-11 00:01:58.306936',1,'mayergomez','Mayer','Gómez','mayergomez@agora.com',1,1,'2026-12-03 18:54:56.534000'),
(6,'pbkdf2_sha256$1000000$r05KY3bR3b8SceggrvISVa$YvUUIZOcUOiXCVjPpt7pvt1GEQVyAMEgRSeT4r7ZyYE=','2026-12-11 00:00:10.102906',0,'coordinador','Laura','Méndez','coordinador@agora.com',1,1,'2026-12-11 00:00:06.322395'),
(7,'pbkdf2_sha256$1000000$UoHi7vmaYjJToysckFFW3s$Irdn9vCwH5U1tHcs8jTGnUK+ewuQ4wUvtLyRTURC5KY=','2026-12-11 00:00:10.821564',0,'disenador','Diego','Rincón','disenador@agora.com',1,1,'2026-12-11 00:00:06.714585'),
(8,'pbkdf2_sha256$1000000$oiBLI9mxuvBXtI3UT9nwXZ$RkCZ1yXItFR2+Te5rkzOCfYF3p6+mgvcOwdV93nhwdI=','2026-12-11 00:00:11.447279',0,'jefe','Patricia','Vargas','jefe@agora.com',0,1,'2026-12-11 00:00:07.092575'),
(9,'pbkdf2_sha256$1000000$CQ31kARekpmRc47QftoSTU$zH97slvrQ5MeYogKQWmilhmaKJMjANi4oi8g3diHqGg=','2026-12-11 00:00:12.163971',0,'logistico','Andrés','Castro','logistico@agora.com',1,1,'2026-12-11 00:00:07.457940'),
(10,'pbkdf2_sha256$1000000$UQJpLVsIvvxuLGgwRKVKMU$qUHl+D01ZFqz0KakQXr1y48q85+LQmp29BmLc2JibNs=','2026-12-11 00:00:12.886881',0,'programador','Valentina','Rojas','programador@agora.com',0,1,'2026-12-11 00:00:07.821139'),
(11,'pbkdf2_sha256$1000000$Ywiqnxr1aMKcvn2vbaP9MX$oaFwdwb0Zxjzi3WpdUiLdrKHgvM3L0kzzepAH2EcQNA=','2026-12-11 00:01:31.806749',0,'docente','Ana','Torres','docente@agora.com',0,1,'2026-12-11 00:00:08.185198');
/*!40000 ALTER TABLE `auth_user` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `auth_user_groups`
--

DROP TABLE IF EXISTS `auth_user_groups`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8mb4 */;
CREATE TABLE `auth_user_groups` (
  `id` bigint(20) NOT NULL AUTO_INCREMENT,
  `user_id` int(11) NOT NULL,
  `group_id` int(11) NOT NULL,
  PRIMARY KEY (`id`),
  UNIQUE KEY `auth_user_groups_user_id_group_id_94350c0c_uniq` (`user_id`,`group_id`),
  KEY `auth_user_groups_group_id_97559544_fk_auth_group_id` (`group_id`),
  CONSTRAINT `auth_user_groups_group_id_97559544_fk_auth_group_id` FOREIGN KEY (`group_id`) REFERENCES `auth_group` (`id`),
  CONSTRAINT `auth_user_groups_user_id_6a12ed8b_fk_auth_user_id` FOREIGN KEY (`user_id`) REFERENCES `auth_user` (`id`)
) ENGINE=InnoDB AUTO_INCREMENT=11 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `auth_user_groups`
--

LOCK TABLES `auth_user_groups` WRITE;
/*!40000 ALTER TABLE `auth_user_groups` DISABLE KEYS */;
INSERT INTO `auth_user_groups` VALUES
(5,6,2),
(6,7,3),
(7,8,4),
(8,9,5),
(9,10,6),
(10,11,7);
/*!40000 ALTER TABLE `auth_user_groups` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `auth_user_user_permissions`
--

DROP TABLE IF EXISTS `auth_user_user_permissions`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8mb4 */;
CREATE TABLE `auth_user_user_permissions` (
  `id` bigint(20) NOT NULL AUTO_INCREMENT,
  `user_id` int(11) NOT NULL,
  `permission_id` int(11) NOT NULL,
  PRIMARY KEY (`id`),
  UNIQUE KEY `auth_user_user_permissions_user_id_permission_id_14a6b632_uniq` (`user_id`,`permission_id`),
  KEY `auth_user_user_permi_permission_id_1fbb5f2c_fk_auth_perm` (`permission_id`),
  CONSTRAINT `auth_user_user_permi_permission_id_1fbb5f2c_fk_auth_perm` FOREIGN KEY (`permission_id`) REFERENCES `auth_permission` (`id`),
  CONSTRAINT `auth_user_user_permissions_user_id_a95ead1b_fk_auth_user_id` FOREIGN KEY (`user_id`) REFERENCES `auth_user` (`id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `auth_user_user_permissions`
--

LOCK TABLES `auth_user_user_permissions` WRITE;
/*!40000 ALTER TABLE `auth_user_user_permissions` DISABLE KEYS */;
/*!40000 ALTER TABLE `auth_user_user_permissions` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `django_admin_log`
--

DROP TABLE IF EXISTS `django_admin_log`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8mb4 */;
CREATE TABLE `django_admin_log` (
  `id` int(11) NOT NULL AUTO_INCREMENT,
  `action_time` datetime(6) NOT NULL,
  `object_id` longtext DEFAULT NULL,
  `object_repr` varchar(200) NOT NULL,
  `action_flag` smallint(5) unsigned NOT NULL CHECK (`action_flag` >= 0),
  `change_message` longtext NOT NULL,
  `content_type_id` int(11) DEFAULT NULL,
  `user_id` int(11) NOT NULL,
  PRIMARY KEY (`id`),
  KEY `django_admin_log_content_type_id_c4bce8eb_fk_django_co` (`content_type_id`),
  KEY `django_admin_log_user_id_c564eba6_fk_auth_user_id` (`user_id`),
  CONSTRAINT `django_admin_log_content_type_id_c4bce8eb_fk_django_co` FOREIGN KEY (`content_type_id`) REFERENCES `django_content_type` (`id`),
  CONSTRAINT `django_admin_log_user_id_c564eba6_fk_auth_user_id` FOREIGN KEY (`user_id`) REFERENCES `auth_user` (`id`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `django_admin_log`
--

LOCK TABLES `django_admin_log` WRITE;
/*!40000 ALTER TABLE `django_admin_log` DISABLE KEYS */;
/*!40000 ALTER TABLE `django_admin_log` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `django_content_type`
--

DROP TABLE IF EXISTS `django_content_type`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8mb4 */;
CREATE TABLE `django_content_type` (
  `id` int(11) NOT NULL AUTO_INCREMENT,
  `app_label` varchar(100) NOT NULL,
  `model` varchar(100) NOT NULL,
  PRIMARY KEY (`id`),
  UNIQUE KEY `django_content_type_app_label_model_76bd3d3b_uniq` (`app_label`,`model`)
) ENGINE=InnoDB AUTO_INCREMENT=11 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `django_content_type`
--

LOCK TABLES `django_content_type` WRITE;
/*!40000 ALTER TABLE `django_content_type` DISABLE KEYS */;
INSERT INTO `django_content_type` VALUES
(1,'admin','logentry'),
(3,'auth','group'),
(2,'auth','permission'),
(4,'auth','user'),
(5,'contenttypes','contenttype'),
(10,'scheduler','academicsession'),
(7,'scheduler','cohort'),
(8,'scheduler','instructor'),
(9,'scheduler','room'),
(6,'sessions','session');
/*!40000 ALTER TABLE `django_content_type` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `django_migrations`
--

DROP TABLE IF EXISTS `django_migrations`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8mb4 */;
CREATE TABLE `django_migrations` (
  `id` bigint(20) NOT NULL AUTO_INCREMENT,
  `app` varchar(255) NOT NULL,
  `name` varchar(255) NOT NULL,
  `applied` datetime(6) NOT NULL,
  PRIMARY KEY (`id`)
) ENGINE=InnoDB AUTO_INCREMENT=21 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `django_migrations`
--

LOCK TABLES `django_migrations` WRITE;
/*!40000 ALTER TABLE `django_migrations` DISABLE KEYS */;
INSERT INTO `django_migrations` VALUES
(1,'contenttypes','0001_initial','2026-12-03 19:46:56.284202'),
(2,'auth','0001_initial','2026-12-03 19:46:56.410901'),
(3,'admin','0001_initial','2026-12-03 19:46:56.441326'),
(4,'admin','0002_logentry_remove_auto_add','2026-12-03 19:46:56.445513'),
(5,'admin','0003_logentry_add_action_flag_choices','2026-12-03 19:46:56.449210'),
(6,'contenttypes','0002_remove_content_type_name','2026-12-03 19:46:56.474838'),
(7,'auth','0002_alter_permission_name_max_length','2026-12-03 19:46:56.489078'),
(8,'auth','0003_alter_user_email_max_length','2026-12-03 19:46:56.499112'),
(9,'auth','0004_alter_user_username_opts','2026-12-03 19:46:56.502830'),
(10,'auth','0005_alter_user_last_login_null','2026-12-03 19:46:56.516464'),
(11,'auth','0006_require_contenttypes_0002','2026-12-03 19:46:56.517339'),
(12,'auth','0007_alter_validators_add_error_messages','2026-12-03 19:46:56.520970'),
(13,'auth','0008_alter_user_username_max_length','2026-12-03 19:46:56.531477'),
(14,'auth','0009_alter_user_last_name_max_length','2026-12-03 19:46:56.541055'),
(15,'auth','0010_alter_group_name_max_length','2026-12-03 19:46:56.551397'),
(16,'auth','0011_update_proxy_permissions','2026-12-03 19:46:56.555076'),
(17,'auth','0012_alter_user_first_name_max_length','2026-12-03 19:46:56.564497'),
(18,'scheduler','0001_initial','2026-12-03 19:46:56.638841'),
(19,'sessions','0001_initial','2026-12-03 19:46:56.649010'),
(20,'scheduler','0002_roles_y_cuenta_docente','2026-12-10 23:47:48.494415');
/*!40000 ALTER TABLE `django_migrations` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `django_session`
--

DROP TABLE IF EXISTS `django_session`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8mb4 */;
CREATE TABLE `django_session` (
  `session_key` varchar(40) NOT NULL,
  `session_data` longtext NOT NULL,
  `expire_date` datetime(6) NOT NULL,
  PRIMARY KEY (`session_key`),
  KEY `django_session_expire_date_a5c62663` (`expire_date`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Table structure for table `scheduler_academicsession`
--

DROP TABLE IF EXISTS `scheduler_academicsession`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8mb4 */;
CREATE TABLE `scheduler_academicsession` (
  `id` bigint(20) NOT NULL AUTO_INCREMENT,
  `title` varchar(140) NOT NULL,
  `date` date NOT NULL,
  `start_time` time(6) NOT NULL,
  `end_time` time(6) NOT NULL,
  `status` varchar(12) NOT NULL,
  `notes` longtext NOT NULL,
  `created_at` datetime(6) NOT NULL,
  `updated_at` datetime(6) NOT NULL,
  `created_by_id` int(11) DEFAULT NULL,
  `cohort_id` bigint(20) NOT NULL,
  `instructor_id` bigint(20) NOT NULL,
  `room_id` bigint(20) NOT NULL,
  PRIMARY KEY (`id`),
  KEY `scheduler_academicsession_created_by_id_19c8d125_fk_auth_user_id` (`created_by_id`),
  KEY `scheduler_academicse_cohort_id_98bb1c7d_fk_scheduler` (`cohort_id`),
  KEY `scheduler_academicse_instructor_id_1b109b38_fk_scheduler` (`instructor_id`),
  KEY `scheduler_academicsession_room_id_cc74eddb_fk_scheduler_room_id` (`room_id`),
  KEY `scheduler_a_date_57eb79_idx` (`date`,`start_time`),
  CONSTRAINT `scheduler_academicse_cohort_id_98bb1c7d_fk_scheduler` FOREIGN KEY (`cohort_id`) REFERENCES `scheduler_cohort` (`id`),
  CONSTRAINT `scheduler_academicse_instructor_id_1b109b38_fk_scheduler` FOREIGN KEY (`instructor_id`) REFERENCES `scheduler_instructor` (`id`),
  CONSTRAINT `scheduler_academicsession_created_by_id_19c8d125_fk_auth_user_id` FOREIGN KEY (`created_by_id`) REFERENCES `auth_user` (`id`),
  CONSTRAINT `scheduler_academicsession_room_id_cc74eddb_fk_scheduler_room_id` FOREIGN KEY (`room_id`) REFERENCES `scheduler_room` (`id`)
) ENGINE=InnoDB AUTO_INCREMENT=8 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `scheduler_academicsession`
--

LOCK TABLES `scheduler_academicsession` WRITE;
/*!40000 ALTER TABLE `scheduler_academicsession` DISABLE KEYS */;
INSERT INTO `scheduler_academicsession` VALUES
(1,'Programación Web','2026-12-01','08:00:00.000000','10:00:00.000000','scheduled','','2026-12-03 18:54:56.942000','2026-12-03 18:54:56.942000',1,1,1,1),
(2,'Producción audiovisual','2026-12-02','14:00:00.000000','16:00:00.000000','scheduled','','2026-12-03 18:54:56.948000','2026-12-03 18:54:56.948000',1,3,3,2),
(3,'Herramientas ofimáticas','2026-12-03','10:00:00.000000','12:00:00.000000','scheduled','','2026-12-03 18:54:56.954000','2026-12-03 18:54:56.954000',1,2,2,3),
(5,'Programación Web','2026-12-08','08:00:00.000000','10:00:00.000000','scheduled','','2026-12-10 23:50:28.230656','2026-12-10 23:50:28.230673',1,1,1,1),
(6,'Producción audiovisual','2026-12-09','14:00:00.000000','16:00:00.000000','scheduled','','2026-12-10 23:50:28.235273','2026-12-10 23:50:28.235284',1,3,3,2),
(7,'Herramientas ofimáticas','2026-12-10','10:00:00.000000','12:00:00.000000','scheduled','','2026-12-10 23:50:28.239253','2026-12-10 23:50:28.239262',1,2,2,3);
/*!40000 ALTER TABLE `scheduler_academicsession` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `scheduler_cohort`
--

DROP TABLE IF EXISTS `scheduler_cohort`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8mb4 */;
CREATE TABLE `scheduler_cohort` (
  `id` bigint(20) NOT NULL AUTO_INCREMENT,
  `code` varchar(20) NOT NULL,
  `program` varchar(160) NOT NULL,
  `active` tinyint(1) NOT NULL,
  PRIMARY KEY (`id`),
  UNIQUE KEY `code` (`code`)
) ENGINE=InnoDB AUTO_INCREMENT=4 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `scheduler_cohort`
--

LOCK TABLES `scheduler_cohort` WRITE;
/*!40000 ALTER TABLE `scheduler_cohort` DISABLE KEYS */;
INSERT INTO `scheduler_cohort` VALUES
(1,'2845001','Análisis y desarrollo de software',1),
(2,'2845002','Gestión administrativa',1),
(3,'2845003','Producción multimedia',1);
/*!40000 ALTER TABLE `scheduler_cohort` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `scheduler_instructor`
--

DROP TABLE IF EXISTS `scheduler_instructor`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8mb4 */;
CREATE TABLE `scheduler_instructor` (
  `id` bigint(20) NOT NULL AUTO_INCREMENT,
  `name` varchar(120) NOT NULL,
  `email` varchar(254) NOT NULL,
  `max_weekly_hours` smallint(5) unsigned NOT NULL CHECK (`max_weekly_hours` >= 0),
  `active` tinyint(1) NOT NULL,
  `user_id` int(11) DEFAULT NULL,
  PRIMARY KEY (`id`),
  UNIQUE KEY `user_id` (`user_id`),
  CONSTRAINT `scheduler_instructor_user_id_b49af173_fk_auth_user_id` FOREIGN KEY (`user_id`) REFERENCES `auth_user` (`id`)
) ENGINE=InnoDB AUTO_INCREMENT=4 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `scheduler_instructor`
--

LOCK TABLES `scheduler_instructor` WRITE;
/*!40000 ALTER TABLE `scheduler_instructor` DISABLE KEYS */;
INSERT INTO `scheduler_instructor` VALUES
(1,'Ana Torres','ana@agora.local',20,1,11),
(2,'Luis Pérez','luis@agora.local',20,1,NULL),
(3,'Carolina Ruiz','carolina@agora.local',20,1,NULL);
/*!40000 ALTER TABLE `scheduler_instructor` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `scheduler_room`
--

DROP TABLE IF EXISTS `scheduler_room`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8mb4 */;
CREATE TABLE `scheduler_room` (
  `id` bigint(20) NOT NULL AUTO_INCREMENT,
  `code` varchar(20) NOT NULL,
  `name` varchar(100) NOT NULL,
  `capacity` smallint(5) unsigned NOT NULL CHECK (`capacity` >= 0),
  `active` tinyint(1) NOT NULL,
  PRIMARY KEY (`id`),
  UNIQUE KEY `code` (`code`)
) ENGINE=InnoDB AUTO_INCREMENT=4 DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `scheduler_room`
--

LOCK TABLES `scheduler_room` WRITE;
/*!40000 ALTER TABLE `scheduler_room` DISABLE KEYS */;
INSERT INTO `scheduler_room` VALUES
(1,'A-101','Aula de software',30,1),
(2,'B-202','Laboratorio multimedia',24,1),
(3,'C-303','Aula multipropósito',36,1);
/*!40000 ALTER TABLE `scheduler_room` ENABLE KEYS */;
UNLOCK TABLES;
/*!40103 SET TIME_ZONE=@OLD_TIME_ZONE */;

/*!40101 SET SQL_MODE=@OLD_SQL_MODE */;
/*!40014 SET FOREIGN_KEY_CHECKS=@OLD_FOREIGN_KEY_CHECKS */;
/*!40014 SET UNIQUE_CHECKS=@OLD_UNIQUE_CHECKS */;
/*!40101 SET CHARACTER_SET_CLIENT=@OLD_CHARACTER_SET_CLIENT */;
/*!40101 SET CHARACTER_SET_RESULTS=@OLD_CHARACTER_SET_RESULTS */;
/*!40101 SET COLLATION_CONNECTION=@OLD_COLLATION_CONNECTION */;
/*!40111 SET SQL_NOTES=@OLD_SQL_NOTES */;

-- Dump completed
