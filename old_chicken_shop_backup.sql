-- MariaDB dump 10.19  Distrib 10.4.27-MariaDB, for Win64 (AMD64)
--
-- Host: 127.0.0.1    Database: chicken_shop
-- ------------------------------------------------------
-- Server version	10.4.27-MariaDB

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
-- Table structure for table `customers`
--

DROP TABLE IF EXISTS `customers`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8 */;
CREATE TABLE `customers` (
  `id` int(11) NOT NULL AUTO_INCREMENT,
  `name` varchar(255) NOT NULL,
  `phone` varchar(20) DEFAULT NULL,
  `address` text DEFAULT NULL,
  `type` varchar(50) DEFAULT 'Regular',
  `credit_balance` decimal(10,2) DEFAULT 0.00,
  `join_date` date DEFAULT NULL,
  `created_at` timestamp NOT NULL DEFAULT current_timestamp(),
  PRIMARY KEY (`id`)
) ENGINE=InnoDB AUTO_INCREMENT=9 DEFAULT CHARSET=latin1 COLLATE=latin1_swedish_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `customers`
--

LOCK TABLES `customers` WRITE;
/*!40000 ALTER TABLE `customers` DISABLE KEYS */;
INSERT INTO `customers` VALUES (1,'Sharif lanjekar','0000000000','Lanja','Fixed',0.00,'2025-12-15','2025-12-14 23:25:45'),(2,'Depak Bhai','','','Fixed',27932.80,'2026-01-27','2026-01-27 08:35:45'),(3,'depak bhai','','','Fixed',0.00,'2026-01-27','2026-01-27 08:36:13'),(4,'Kulkarni','','','Regular',40311.12,'2026-01-27','2026-01-27 09:40:30'),(5,'Happy Dhaba','','','Fixed',0.00,'2026-01-27','2026-01-27 09:45:35'),(6,'waghte','','','Regular',3094.00,'2026-01-27','2026-01-27 09:49:25'),(7,'Muaaz','','','Regular',40800.00,'2026-01-30','2026-01-30 10:16:09'),(8,'rahil','9405013913','rajapur','Regular',100.00,'2026-02-22','2026-02-22 16:35:09');
/*!40000 ALTER TABLE `customers` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `employees`
--

DROP TABLE IF EXISTS `employees`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8 */;
CREATE TABLE `employees` (
  `id` int(11) NOT NULL AUTO_INCREMENT,
  `name` varchar(255) NOT NULL,
  `phone` varchar(20) DEFAULT NULL,
  `address` text DEFAULT NULL,
  `position` varchar(100) DEFAULT NULL,
  `salary` decimal(10,2) DEFAULT NULL,
  `join_date` date DEFAULT NULL,
  `created_at` timestamp NOT NULL DEFAULT current_timestamp(),
  PRIMARY KEY (`id`)
) ENGINE=InnoDB DEFAULT CHARSET=latin1 COLLATE=latin1_swedish_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `employees`
--

LOCK TABLES `employees` WRITE;
/*!40000 ALTER TABLE `employees` DISABLE KEYS */;
/*!40000 ALTER TABLE `employees` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `expenses`
--

DROP TABLE IF EXISTS `expenses`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8 */;
CREATE TABLE `expenses` (
  `id` int(11) NOT NULL AUTO_INCREMENT,
  `feed_id` int(11) DEFAULT NULL,
  `mortality_id` int(11) DEFAULT NULL,
  `customer_id` int(11) DEFAULT NULL,
  `date` date DEFAULT NULL,
  `type` varchar(100) DEFAULT NULL,
  `description` text DEFAULT NULL,
  `amount` decimal(10,2) DEFAULT NULL,
  `created_at` timestamp NOT NULL DEFAULT current_timestamp(),
  PRIMARY KEY (`id`),
  KEY `fk_expenses_customer` (`customer_id`),
  CONSTRAINT `fk_expenses_customer` FOREIGN KEY (`customer_id`) REFERENCES `customers` (`id`) ON DELETE SET NULL
) ENGINE=InnoDB AUTO_INCREMENT=32 DEFAULT CHARSET=latin1 COLLATE=latin1_swedish_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `expenses`
--

LOCK TABLES `expenses` WRITE;
/*!40000 ALTER TABLE `expenses` DISABLE KEYS */;
INSERT INTO `expenses` VALUES (1,NULL,NULL,NULL,'2025-12-15','Credit Payment','Credit payment from Sharif lanjekar',-300.00,'2025-12-14 23:29:06'),(2,NULL,NULL,NULL,'2026-01-01','Feed Purchase','Feed purchase from SHETYE',17228.00,'2026-01-01 18:37:00'),(3,NULL,NULL,NULL,'2026-01-02','Feed Purchase','Feed purchase from shetye',32975.90,'2026-01-02 18:49:06'),(4,NULL,NULL,NULL,'2026-01-02','Feed Purchase','Feed purchase from shetye',12199.20,'2026-01-02 18:52:53'),(5,NULL,NULL,NULL,'2026-01-03','Feed Purchase','Feed purchase from shetye',13576.70,'2026-01-03 19:16:33'),(6,NULL,NULL,NULL,'2026-01-03','Feed Purchase','Feed purchase from shetye',7314.00,'2026-01-03 19:17:25'),(7,NULL,NULL,NULL,'2026-01-04','Feed Purchase','Feed purchase from shetye',11336.80,'2026-01-06 18:09:35'),(8,NULL,NULL,NULL,'2026-01-04','Feed Purchase','Feed purchase from shetye',31928.40,'2026-01-06 18:10:40'),(9,NULL,NULL,NULL,'2026-01-05','Feed Purchase','Feed purchase from shetye',15630.00,'2026-01-06 18:16:03'),(10,NULL,NULL,NULL,'2026-01-06','Feed Purchase','Feed purchase from shetye',6140.80,'2026-01-06 18:17:12'),(11,NULL,NULL,NULL,'2026-01-06','Feed Purchase','Feed purchase from shetye',28161.50,'2026-01-06 18:18:13'),(12,NULL,NULL,NULL,'2026-01-07','Feed Purchase','Feed purchase from shetye',12144.80,'2026-01-07 17:27:38'),(13,NULL,NULL,NULL,'2026-01-07','Feed Purchase','Feed purchase from shetye',32163.00,'2026-01-07 17:28:16'),(14,NULL,NULL,NULL,'2026-01-07','Feed Purchase','Feed purchase from shetye',17214.00,'2026-01-08 07:52:39'),(15,NULL,NULL,NULL,'2026-01-08','Feed Purchase','Feed purchase from shetye',21955.40,'2026-01-10 07:12:42'),(16,NULL,NULL,NULL,'2026-01-09','Feed Purchase','Feed purchase from shetye',37372.50,'2026-01-10 07:14:08'),(17,NULL,NULL,NULL,'2026-01-09','Feed Purchase','Feed purchase from shetye',6520.80,'2026-01-10 07:15:04'),(18,NULL,NULL,NULL,'2026-01-11','Feed Purchase','Feed purchase from shetye',4732.80,'2026-01-11 21:38:38'),(19,NULL,NULL,NULL,'2026-01-11','Feed Purchase','Feed purchase from shetye',15287.40,'2026-01-11 21:40:13'),(20,NULL,NULL,NULL,'2026-01-10','Feed Purchase','Feed purchase from shetye',5395.80,'2026-01-11 21:41:52'),(21,NULL,NULL,NULL,'2026-01-11','Feed Purchase','Feed purchase from shetye',21038.00,'2026-01-12 05:10:21'),(22,NULL,NULL,NULL,'2026-01-12','Feed Purchase','Feed purchase from shetye',18541.70,'2026-01-12 05:11:15'),(23,NULL,NULL,NULL,'2026-01-13','Feed Purchase','Feed purchase from shetye',26219.00,'2026-01-13 07:22:46'),(24,NULL,NULL,NULL,'2026-01-13','Feed Purchase','Feed purchase from shetye',8010.60,'2026-01-13 07:23:57'),(25,NULL,NULL,NULL,'2026-01-10','Feed Purchase','Feed purchase from shetye',15975.80,'2026-01-13 13:53:43'),(26,NULL,NULL,NULL,'2026-01-14','Feed Purchase','Feed purchase from shetye',29296.20,'2026-01-14 02:52:44'),(27,NULL,NULL,NULL,'2026-01-14','Feed Purchase','Feed purchase from shetye',7915.80,'2026-01-14 02:53:21'),(28,NULL,NULL,NULL,'2026-01-27','Credit Payment','Credit payment from Sharif lanjekar',-300.00,'2026-01-27 08:34:49'),(29,NULL,NULL,NULL,'2026-01-27','Credit Payment','Credit payment from Sharif lanjekar',-4041.00,'2026-01-27 08:39:38'),(30,NULL,NULL,NULL,'2026-01-29','Credit Payment','Credit payment from waghte',-200.00,'2026-01-29 15:42:08'),(31,27,NULL,NULL,'2026-02-22','Feed Purchase','Feed purchase from Shetye',110.00,'2026-02-22 16:55:59');
/*!40000 ALTER TABLE `expenses` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `feed_purchases`
--

DROP TABLE IF EXISTS `feed_purchases`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8 */;
CREATE TABLE `feed_purchases` (
  `id` int(11) NOT NULL AUTO_INCREMENT,
  `date` date DEFAULT NULL,
  `supplier` varchar(255) DEFAULT NULL,
  `quantity` decimal(10,2) DEFAULT NULL,
  `price_per_unit` decimal(10,2) DEFAULT NULL,
  `total_amount` decimal(10,2) DEFAULT NULL,
  `created_at` timestamp NOT NULL DEFAULT current_timestamp(),
  PRIMARY KEY (`id`)
) ENGINE=InnoDB AUTO_INCREMENT=28 DEFAULT CHARSET=latin1 COLLATE=latin1_swedish_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `feed_purchases`
--

LOCK TABLES `feed_purchases` WRITE;
/*!40000 ALTER TABLE `feed_purchases` DISABLE KEYS */;
INSERT INTO `feed_purchases` VALUES (1,'2026-01-01','SHETYE',118.00,146.00,17228.00,'2026-01-01 18:37:00'),(2,'2026-01-02','shetye',240.70,137.00,32975.90,'2026-01-02 18:49:06'),(3,'2026-01-02','shetye',88.40,138.00,12199.20,'2026-01-02 18:52:53'),(4,'2026-01-03','shetye',99.10,137.00,13576.70,'2026-01-03 19:16:33'),(5,'2026-01-03','shetye',53.00,138.00,7314.00,'2026-01-03 19:17:25'),(6,'2026-01-04','shetye',76.60,148.00,11336.80,'2026-01-06 18:09:35'),(7,'2026-01-04','shetye',217.20,147.00,31928.40,'2026-01-06 18:10:40'),(8,'2026-01-05','shetye',104.20,150.00,15630.00,'2026-01-06 18:16:03'),(9,'2026-01-06','shetye',40.40,152.00,6140.80,'2026-01-06 18:17:12'),(10,'2026-01-06','shetye',186.50,151.00,28161.50,'2026-01-06 18:18:13'),(11,'2026-01-07','shetye',79.90,152.00,12144.80,'2026-01-07 17:27:38'),(12,'2026-01-07','shetye',213.00,151.00,32163.00,'2026-01-07 17:28:16'),(13,'2026-01-07','shetye',114.00,151.00,17214.00,'2026-01-08 07:52:39'),(14,'2026-01-08','shetye',145.40,151.00,21955.40,'2026-01-10 07:12:42'),(15,'2026-01-09','shetye',247.50,151.00,37372.50,'2026-01-10 07:14:07'),(16,'2026-01-09','shetye',42.90,152.00,6520.80,'2026-01-10 07:15:04'),(17,'2026-01-11','shetye',81.60,58.00,4732.80,'2026-01-11 21:38:38'),(18,'2026-01-11','shetye',268.20,57.00,15287.40,'2026-01-11 21:40:13'),(19,'2026-01-10','shetye',105.80,51.00,5395.80,'2026-01-11 21:41:52'),(20,'2026-01-11','shetye',134.00,157.00,21038.00,'2026-01-12 05:10:21'),(21,'2026-01-12','shetye',118.10,157.00,18541.70,'2026-01-12 05:11:15'),(22,'2026-01-13','shetye',167.00,157.00,26219.00,'2026-01-13 07:22:46'),(23,'2026-01-13','shetye',50.70,158.00,8010.60,'2026-01-13 07:23:57'),(24,'2026-01-10','shetye',105.80,151.00,15975.80,'2026-01-13 13:53:43'),(25,'2026-01-14','shetye',186.60,157.00,29296.20,'2026-01-14 02:52:44'),(26,'2026-01-14','shetye',50.10,158.00,7915.80,'2026-01-14 02:53:21'),(27,'2026-02-22','Shetye',11.00,10.00,110.00,'2026-02-22 16:55:59');
/*!40000 ALTER TABLE `feed_purchases` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `mortality_records`
--

DROP TABLE IF EXISTS `mortality_records`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8 */;
CREATE TABLE `mortality_records` (
  `id` int(11) NOT NULL AUTO_INCREMENT,
  `date` date DEFAULT NULL,
  `count` int(11) DEFAULT NULL,
  `reason` text DEFAULT NULL,
  `loss_amount` decimal(10,2) DEFAULT NULL,
  `created_at` timestamp NOT NULL DEFAULT current_timestamp(),
  PRIMARY KEY (`id`)
) ENGINE=InnoDB DEFAULT CHARSET=latin1 COLLATE=latin1_swedish_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `mortality_records`
--

LOCK TABLES `mortality_records` WRITE;
/*!40000 ALTER TABLE `mortality_records` DISABLE KEYS */;
/*!40000 ALTER TABLE `mortality_records` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `products`
--

DROP TABLE IF EXISTS `products`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8 */;
CREATE TABLE `products` (
  `id` int(11) NOT NULL AUTO_INCREMENT,
  `name` varchar(255) NOT NULL,
  `price` decimal(10,2) NOT NULL,
  `unit` varchar(50) DEFAULT NULL,
  `category` varchar(100) DEFAULT NULL,
  `created_at` timestamp NOT NULL DEFAULT current_timestamp(),
  PRIMARY KEY (`id`)
) ENGINE=InnoDB AUTO_INCREMENT=9 DEFAULT CHARSET=latin1 COLLATE=latin1_swedish_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `products`
--

LOCK TABLES `products` WRITE;
/*!40000 ALTER TABLE `products` DISABLE KEYS */;
INSERT INTO `products` VALUES (1,'Whole Chicken',280.00,'kg','Chicken','2025-12-11 09:11:05'),(2,'Chicken Legs',280.00,'kg','Chicken','2025-12-11 09:11:05'),(3,'Chicken Breast',400.00,'kg','Chicken','2025-12-11 09:11:05'),(4,'Chicken Wings',280.00,'kg','Chicken','2025-12-11 09:11:05'),(5,'Eggs',8.00,'piece','Eggs','2025-12-11 09:11:05'),(6,'Khaddhya',50.00,'kg','Feed','2025-12-14 23:32:45'),(7,'Murgi',180.00,'kg','Chicken','2025-12-14 23:34:37'),(8,'old balance',10000.00,'kg','Other','2026-01-30 10:20:58');
/*!40000 ALTER TABLE `products` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `sale_items`
--

DROP TABLE IF EXISTS `sale_items`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8 */;
CREATE TABLE `sale_items` (
  `id` int(11) NOT NULL AUTO_INCREMENT,
  `sale_id` int(11) NOT NULL,
  `product_name` varchar(255) DEFAULT NULL,
  `quantity` decimal(10,2) DEFAULT NULL,
  `price` decimal(10,2) DEFAULT NULL,
  `unit` varchar(50) DEFAULT NULL,
  `created_at` timestamp NOT NULL DEFAULT current_timestamp(),
  PRIMARY KEY (`id`),
  KEY `sale_id` (`sale_id`),
  CONSTRAINT `sale_items_ibfk_1` FOREIGN KEY (`sale_id`) REFERENCES `sales` (`id`) ON DELETE CASCADE
) ENGINE=InnoDB AUTO_INCREMENT=11 DEFAULT CHARSET=latin1 COLLATE=latin1_swedish_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `sale_items`
--

LOCK TABLES `sale_items` WRITE;
/*!40000 ALTER TABLE `sale_items` DISABLE KEYS */;
INSERT INTO `sale_items` VALUES (1,1,'Whole Chicken',1.00,200.00,'kg','2025-12-14 23:28:40'),(2,1,'Chicken Breast',1.00,400.00,'kg','2025-12-14 23:28:40'),(3,2,'Murgi',22.45,180.00,'kg','2026-01-27 08:38:07'),(4,3,'Murgi',28.00,997.60,'kg','2026-01-27 09:39:08'),(5,4,'Murgi',40.40,997.80,'kg','2026-01-27 09:43:03'),(6,5,'Chicken Breast',30.00,109.80,'kg','2026-01-27 09:56:46'),(7,6,'Chicken Breast',1.00,400.00,'kg','2026-01-30 10:18:29'),(8,6,'Chicken Breast',1.00,400.00,'kg','2026-01-30 10:18:29'),(9,7,'old balance',40.00,1000.00,'kg','2026-01-30 10:23:07'),(10,8,'Chicken Breast',1.00,400.00,'kg','2026-02-22 16:35:32');
/*!40000 ALTER TABLE `sale_items` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Table structure for table `sales`
--

DROP TABLE IF EXISTS `sales`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8 */;
CREATE TABLE `sales` (
  `id` int(11) NOT NULL AUTO_INCREMENT,
  `customer_id` int(11) DEFAULT NULL,
  `date` datetime DEFAULT NULL,
  `total_amount` decimal(10,2) DEFAULT NULL,
  `paid_amount` decimal(10,2) DEFAULT NULL,
  `due_amount` decimal(10,2) DEFAULT NULL,
  `payment_method` varchar(50) DEFAULT NULL,
  `created_at` timestamp NOT NULL DEFAULT current_timestamp(),
  PRIMARY KEY (`id`),
  KEY `customer_id` (`customer_id`),
  CONSTRAINT `sales_ibfk_1` FOREIGN KEY (`customer_id`) REFERENCES `customers` (`id`) ON DELETE SET NULL
) ENGINE=InnoDB AUTO_INCREMENT=9 DEFAULT CHARSET=latin1 COLLATE=latin1_swedish_ci;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Dumping data for table `sales`
--

LOCK TABLES `sales` WRITE;
/*!40000 ALTER TABLE `sales` DISABLE KEYS */;
INSERT INTO `sales` VALUES (1,1,'2025-12-15 04:58:40',600.00,0.00,0.00,'Cash','2025-12-14 23:28:40'),(2,1,'2026-01-27 14:08:07',4041.00,0.00,0.00,'Cash','2026-01-27 08:38:07'),(3,2,'2026-01-27 15:09:08',27932.80,0.00,27932.80,'Cash','2026-01-27 09:39:08'),(4,4,'2026-01-27 15:13:03',40311.12,0.00,40311.12,'Cash','2026-01-27 09:43:03'),(5,6,'2026-01-27 15:26:46',3294.00,0.00,3094.00,'Cash','2026-01-27 09:56:46'),(6,7,'2026-01-30 15:48:29',800.00,0.00,800.00,'Cash','2026-01-30 10:18:29'),(7,7,'2026-01-30 15:53:07',40000.00,0.00,40000.00,'Cash','2026-01-30 10:23:07'),(8,8,'2026-02-22 22:05:32',400.00,300.00,100.00,'Cash','2026-02-22 16:35:32');
/*!40000 ALTER TABLE `sales` ENABLE KEYS */;
UNLOCK TABLES;

--
-- Dumping events for database 'chicken_shop'
--

--
-- Dumping routines for database 'chicken_shop'
--
/*!40103 SET TIME_ZONE=@OLD_TIME_ZONE */;

/*!40101 SET SQL_MODE=@OLD_SQL_MODE */;
/*!40014 SET FOREIGN_KEY_CHECKS=@OLD_FOREIGN_KEY_CHECKS */;
/*!40014 SET UNIQUE_CHECKS=@OLD_UNIQUE_CHECKS */;
/*!40101 SET CHARACTER_SET_CLIENT=@OLD_CHARACTER_SET_CLIENT */;
/*!40101 SET CHARACTER_SET_RESULTS=@OLD_CHARACTER_SET_RESULTS */;
/*!40101 SET COLLATION_CONNECTION=@OLD_COLLATION_CONNECTION */;
/*!40111 SET SQL_NOTES=@OLD_SQL_NOTES */;

-- Dump completed on 2026-02-22 22:26:15
