-- MySQL Workbench Forward Engineering

SET @OLD_UNIQUE_CHECKS=@@UNIQUE_CHECKS, UNIQUE_CHECKS=0;
SET @OLD_FOREIGN_KEY_CHECKS=@@FOREIGN_KEY_CHECKS, FOREIGN_KEY_CHECKS=0;
SET @OLD_SQL_MODE=@@SQL_MODE, SQL_MODE='ONLY_FULL_GROUP_BY,STRICT_TRANS_TABLES,NO_ZERO_IN_DATE,NO_ZERO_DATE,ERROR_FOR_DIVISION_BY_ZERO,NO_ENGINE_SUBSTITUTION';

-- -----------------------------------------------------
-- Schema mydb
-- -----------------------------------------------------
-- -----------------------------------------------------
-- Schema food_dept
-- -----------------------------------------------------

-- -----------------------------------------------------
-- Schema food_dept
-- -----------------------------------------------------
CREATE SCHEMA IF NOT EXISTS `food_dept` DEFAULT CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci ;
USE `food_dept` ;

-- -----------------------------------------------------
-- Table `food_dept`.`category`
-- -----------------------------------------------------
CREATE TABLE IF NOT EXISTS `food_dept`.`category` (
  `id_category` INT NOT NULL AUTO_INCREMENT,
  `name` VARCHAR(100) NOT NULL,
  `description` VARCHAR(255) NULL DEFAULT NULL,
  `discount_percent` DECIMAL(5,2) NOT NULL DEFAULT '0.00',
  PRIMARY KEY (`id_category`),
  UNIQUE INDEX `name` (`name` ASC) VISIBLE)
ENGINE = InnoDB
AUTO_INCREMENT = 5
DEFAULT CHARACTER SET = utf8mb4
COLLATE = utf8mb4_unicode_ci;


-- -----------------------------------------------------
-- Table `food_dept`.`beneficiary`
-- -----------------------------------------------------
CREATE TABLE IF NOT EXISTS `food_dept`.`beneficiary` (
  `id_beneficiary` INT NOT NULL AUTO_INCREMENT,
  `full_name` VARCHAR(100) NOT NULL,
  `birth_date` DATE NOT NULL,
  `phone` VARCHAR(20) NULL DEFAULT NULL,
  `address` VARCHAR(150) NULL DEFAULT NULL,
  `status` VARCHAR(20) NOT NULL DEFAULT 'на рассмотрении',
  `id_category` INT NOT NULL,
  PRIMARY KEY (`id_beneficiary`),
  INDEX `fk_beneficiary_category` (`id_category` ASC) VISIBLE,
  CONSTRAINT `fk_beneficiary_category`
    FOREIGN KEY (`id_category`)
    REFERENCES `food_dept`.`category` (`id_category`))
ENGINE = InnoDB
AUTO_INCREMENT = 7
DEFAULT CHARACTER SET = utf8mb4
COLLATE = utf8mb4_unicode_ci;


-- -----------------------------------------------------
-- Table `food_dept`.`point`
-- -----------------------------------------------------
CREATE TABLE IF NOT EXISTS `food_dept`.`point` (
  `id_point` INT NOT NULL AUTO_INCREMENT,
  `name` VARCHAR(100) NOT NULL,
  `point_type` VARCHAR(45) NOT NULL,
  `address` VARCHAR(150) NOT NULL,
  `phone` VARCHAR(20) NULL DEFAULT NULL,
  `capacity` INT NOT NULL DEFAULT '0',
  PRIMARY KEY (`id_point`))
ENGINE = InnoDB
AUTO_INCREMENT = 4
DEFAULT CHARACTER SET = utf8mb4
COLLATE = utf8mb4_unicode_ci;


-- -----------------------------------------------------
-- Table `food_dept`.`employee`
-- -----------------------------------------------------
CREATE TABLE IF NOT EXISTS `food_dept`.`employee` (
  `id_employee` INT NOT NULL AUTO_INCREMENT,
  `full_name` VARCHAR(100) NOT NULL,
  `position` VARCHAR(45) NOT NULL,
  `phone` VARCHAR(20) NULL DEFAULT NULL,
  `id_point` INT NOT NULL,
  PRIMARY KEY (`id_employee`),
  INDEX `fk_employee_point` (`id_point` ASC) VISIBLE,
  CONSTRAINT `fk_employee_point`
    FOREIGN KEY (`id_point`)
    REFERENCES `food_dept`.`point` (`id_point`))
ENGINE = InnoDB
AUTO_INCREMENT = 5
DEFAULT CHARACTER SET = utf8mb4
COLLATE = utf8mb4_unicode_ci;


-- -----------------------------------------------------
-- Table `food_dept`.`application`
-- -----------------------------------------------------
CREATE TABLE IF NOT EXISTS `food_dept`.`application` (
  `id_application` INT NOT NULL AUTO_INCREMENT,
  `application_date` DATE NOT NULL,
  `status` VARCHAR(20) NOT NULL DEFAULT 'на рассмотрении',
  `comment` VARCHAR(255) NULL DEFAULT NULL,
  `id_beneficiary` INT NOT NULL,
  `id_employee` INT NOT NULL,
  PRIMARY KEY (`id_application`),
  INDEX `fk_application_beneficiary` (`id_beneficiary` ASC) VISIBLE,
  INDEX `fk_application_employee` (`id_employee` ASC) VISIBLE,
  CONSTRAINT `fk_application_beneficiary`
    FOREIGN KEY (`id_beneficiary`)
    REFERENCES `food_dept`.`beneficiary` (`id_beneficiary`),
  CONSTRAINT `fk_application_employee`
    FOREIGN KEY (`id_employee`)
    REFERENCES `food_dept`.`employee` (`id_employee`))
ENGINE = InnoDB
AUTO_INCREMENT = 7
DEFAULT CHARACTER SET = utf8mb4
COLLATE = utf8mb4_unicode_ci;


-- -----------------------------------------------------
-- Table `food_dept`.`supplier`
-- -----------------------------------------------------
CREATE TABLE IF NOT EXISTS `food_dept`.`supplier` (
  `id_supplier` INT NOT NULL AUTO_INCREMENT,
  `name` VARCHAR(100) NOT NULL,
  `inn` VARCHAR(12) NOT NULL,
  `phone` VARCHAR(20) NULL DEFAULT NULL,
  `address` VARCHAR(150) NULL DEFAULT NULL,
  PRIMARY KEY (`id_supplier`),
  UNIQUE INDEX `inn` (`inn` ASC) VISIBLE)
ENGINE = InnoDB
AUTO_INCREMENT = 3
DEFAULT CHARACTER SET = utf8mb4
COLLATE = utf8mb4_unicode_ci;


-- -----------------------------------------------------
-- Table `food_dept`.`delivery`
-- -----------------------------------------------------
CREATE TABLE IF NOT EXISTS `food_dept`.`delivery` (
  `id_delivery` INT NOT NULL AUTO_INCREMENT,
  `delivery_date` DATE NOT NULL,
  `id_supplier` INT NOT NULL,
  `id_point` INT NOT NULL,
  PRIMARY KEY (`id_delivery`),
  INDEX `fk_delivery_supplier` (`id_supplier` ASC) VISIBLE,
  INDEX `fk_delivery_point` (`id_point` ASC) VISIBLE,
  CONSTRAINT `fk_delivery_point`
    FOREIGN KEY (`id_point`)
    REFERENCES `food_dept`.`point` (`id_point`),
  CONSTRAINT `fk_delivery_supplier`
    FOREIGN KEY (`id_supplier`)
    REFERENCES `food_dept`.`supplier` (`id_supplier`))
ENGINE = InnoDB
AUTO_INCREMENT = 5
DEFAULT CHARACTER SET = utf8mb4
COLLATE = utf8mb4_unicode_ci;


-- -----------------------------------------------------
-- Table `food_dept`.`product`
-- -----------------------------------------------------
CREATE TABLE IF NOT EXISTS `food_dept`.`product` (
  `id_product` INT NOT NULL AUTO_INCREMENT,
  `name` VARCHAR(100) NOT NULL,
  `unit` VARCHAR(10) NOT NULL,
  `calories` INT NULL DEFAULT NULL,
  PRIMARY KEY (`id_product`),
  UNIQUE INDEX `name` (`name` ASC) VISIBLE)
ENGINE = InnoDB
AUTO_INCREMENT = 7
DEFAULT CHARACTER SET = utf8mb4
COLLATE = utf8mb4_unicode_ci;


-- -----------------------------------------------------
-- Table `food_dept`.`delivery_item`
-- -----------------------------------------------------
CREATE TABLE IF NOT EXISTS `food_dept`.`delivery_item` (
  `id_delivery_item` INT NOT NULL AUTO_INCREMENT,
  `quantity` DECIMAL(10,2) NOT NULL,
  `price` DECIMAL(10,2) NOT NULL,
  `id_delivery` INT NOT NULL,
  `id_product` INT NOT NULL,
  PRIMARY KEY (`id_delivery_item`),
  INDEX `fk_ditem_delivery` (`id_delivery` ASC) VISIBLE,
  INDEX `fk_ditem_product` (`id_product` ASC) VISIBLE,
  CONSTRAINT `fk_ditem_delivery`
    FOREIGN KEY (`id_delivery`)
    REFERENCES `food_dept`.`delivery` (`id_delivery`),
  CONSTRAINT `fk_ditem_product`
    FOREIGN KEY (`id_product`)
    REFERENCES `food_dept`.`product` (`id_product`))
ENGINE = InnoDB
AUTO_INCREMENT = 8
DEFAULT CHARACTER SET = utf8mb4
COLLATE = utf8mb4_unicode_ci;


-- -----------------------------------------------------
-- Table `food_dept`.`issue`
-- -----------------------------------------------------
CREATE TABLE IF NOT EXISTS `food_dept`.`issue` (
  `id_issue` INT NOT NULL AUTO_INCREMENT,
  `issue_date` DATE NOT NULL,
  `issue_type` VARCHAR(45) NOT NULL,
  `id_beneficiary` INT NOT NULL,
  `id_point` INT NOT NULL,
  `id_employee` INT NOT NULL,
  PRIMARY KEY (`id_issue`),
  INDEX `fk_issue_beneficiary` (`id_beneficiary` ASC) VISIBLE,
  INDEX `fk_issue_point` (`id_point` ASC) VISIBLE,
  INDEX `fk_issue_employee` (`id_employee` ASC) VISIBLE,
  CONSTRAINT `fk_issue_beneficiary`
    FOREIGN KEY (`id_beneficiary`)
    REFERENCES `food_dept`.`beneficiary` (`id_beneficiary`),
  CONSTRAINT `fk_issue_employee`
    FOREIGN KEY (`id_employee`)
    REFERENCES `food_dept`.`employee` (`id_employee`),
  CONSTRAINT `fk_issue_point`
    FOREIGN KEY (`id_point`)
    REFERENCES `food_dept`.`point` (`id_point`))
ENGINE = InnoDB
AUTO_INCREMENT = 4
DEFAULT CHARACTER SET = utf8mb4
COLLATE = utf8mb4_unicode_ci;


-- -----------------------------------------------------
-- Table `food_dept`.`issue_item`
-- -----------------------------------------------------
CREATE TABLE IF NOT EXISTS `food_dept`.`issue_item` (
  `id_issue_item` INT NOT NULL AUTO_INCREMENT,
  `quantity` DECIMAL(10,2) NOT NULL,
  `id_issue` INT NOT NULL,
  `id_product` INT NOT NULL,
  PRIMARY KEY (`id_issue_item`),
  INDEX `fk_iitem_issue` (`id_issue` ASC) VISIBLE,
  INDEX `fk_iitem_product` (`id_product` ASC) VISIBLE,
  CONSTRAINT `fk_iitem_issue`
    FOREIGN KEY (`id_issue`)
    REFERENCES `food_dept`.`issue` (`id_issue`),
  CONSTRAINT `fk_iitem_product`
    FOREIGN KEY (`id_product`)
    REFERENCES `food_dept`.`product` (`id_product`))
ENGINE = InnoDB
AUTO_INCREMENT = 4
DEFAULT CHARACTER SET = utf8mb4
COLLATE = utf8mb4_unicode_ci;


-- -----------------------------------------------------
-- Table `food_dept`.`stock`
-- -----------------------------------------------------
CREATE TABLE IF NOT EXISTS `food_dept`.`stock` (
  `id_stock` INT NOT NULL AUTO_INCREMENT,
  `quantity` DECIMAL(10,2) NOT NULL DEFAULT '0.00',
  `id_point` INT NOT NULL,
  `id_product` INT NOT NULL,
  PRIMARY KEY (`id_stock`),
  UNIQUE INDEX `uq_stock` (`id_point` ASC, `id_product` ASC) VISIBLE,
  INDEX `fk_stock_product` (`id_product` ASC) VISIBLE,
  CONSTRAINT `fk_stock_point`
    FOREIGN KEY (`id_point`)
    REFERENCES `food_dept`.`point` (`id_point`),
  CONSTRAINT `fk_stock_product`
    FOREIGN KEY (`id_product`)
    REFERENCES `food_dept`.`product` (`id_product`))
ENGINE = InnoDB
AUTO_INCREMENT = 8
DEFAULT CHARACTER SET = utf8mb4
COLLATE = utf8mb4_unicode_ci;

USE `food_dept` ;

-- -----------------------------------------------------
-- function fn_beneficiary_age
-- -----------------------------------------------------

DELIMITER $$
USE `food_dept`$$
CREATE  FUNCTION `fn_beneficiary_age`(p_id INT) RETURNS int
    READS SQL DATA
BEGIN
  DECLARE v_birth DATE;
  SELECT birth_date INTO v_birth FROM beneficiary
   WHERE id_beneficiary = p_id;
  RETURN TIMESTAMPDIFF(YEAR, v_birth, CURDATE());
END$$

DELIMITER ;

-- -----------------------------------------------------
-- function fn_stock_balance
-- -----------------------------------------------------

DELIMITER $$
USE `food_dept`$$
CREATE  FUNCTION `fn_stock_balance`(p_point INT, p_product INT) RETURNS decimal(10,2)
    READS SQL DATA
BEGIN
  DECLARE v_qty DECIMAL(10,2);
  SELECT IFNULL(SUM(quantity), 0) INTO v_qty FROM stock
   WHERE id_point = p_point AND id_product = p_product;
  RETURN v_qty;
END$$

DELIMITER ;

-- -----------------------------------------------------
-- procedure sp_issue_report
-- -----------------------------------------------------

DELIMITER $$
USE `food_dept`$$
CREATE  PROCEDURE `sp_issue_report`(IN p_from DATE, IN p_to DATE)
BEGIN
  SELECT p.name AS point_name,
         c.name AS category_name,
         COUNT(DISTINCT i.id_issue)       AS issues_count,
         COUNT(DISTINCT i.id_beneficiary) AS beneficiaries_count
    FROM issue i
    JOIN point p       ON p.id_point = i.id_point
    JOIN beneficiary b ON b.id_beneficiary = i.id_beneficiary
    JOIN category c    ON c.id_category = b.id_category
   WHERE i.issue_date BETWEEN p_from AND p_to
   GROUP BY p.id_point, p.name, c.id_category, c.name
   ORDER BY p.name, c.name;
END$$

DELIMITER ;

-- -----------------------------------------------------
-- procedure sp_register_issue
-- -----------------------------------------------------

DELIMITER $$
USE `food_dept`$$
CREATE  PROCEDURE `sp_register_issue`(
  IN  p_beneficiary INT,
  IN  p_point       INT,
  IN  p_employee    INT,
  IN  p_type        VARCHAR(45),
  IN  p_product     INT,
  IN  p_quantity    DECIMAL(10,2),
  OUT p_issue_id    INT)
BEGIN
  DECLARE EXIT HANDLER FOR SQLEXCEPTION
  BEGIN
    ROLLBACK;
    RESIGNAL;
  END;
  START TRANSACTION;
    INSERT INTO issue (issue_date, issue_type, id_beneficiary, id_point, id_employee)
    VALUES (CURDATE(), p_type, p_beneficiary, p_point, p_employee);
    SET p_issue_id = LAST_INSERT_ID();
    INSERT INTO issue_item (quantity, id_issue, id_product)
    VALUES (p_quantity, p_issue_id, p_product);
  COMMIT;
END$$

DELIMITER ;
USE `food_dept`;

DELIMITER $$
USE `food_dept`$$
CREATE

TRIGGER `food_dept`.`after_application_update`
AFTER UPDATE ON `food_dept`.`application`
FOR EACH ROW
BEGIN
  IF NEW.status = 'одобрена' AND OLD.status <> 'одобрена' THEN
    UPDATE beneficiary
       SET status = 'активен'
     WHERE id_beneficiary = NEW.id_beneficiary;
  END IF;
END$$

USE `food_dept`$$
CREATE

TRIGGER `food_dept`.`after_delivery_item_insert`
AFTER INSERT ON `food_dept`.`delivery_item`
FOR EACH ROW
BEGIN
  DECLARE v_point INT;
  SELECT id_point INTO v_point FROM delivery
   WHERE id_delivery = NEW.id_delivery;
  INSERT INTO stock (id_point, id_product, quantity)
  VALUES (v_point, NEW.id_product, NEW.quantity)
  ON DUPLICATE KEY UPDATE quantity = quantity + NEW.quantity;
END$$

USE `food_dept`$$
CREATE

TRIGGER `food_dept`.`before_issue_insert`
BEFORE INSERT ON `food_dept`.`issue`
FOR EACH ROW
BEGIN
  DECLARE v_status VARCHAR(20);
  SELECT status INTO v_status FROM beneficiary
   WHERE id_beneficiary = NEW.id_beneficiary;
  IF v_status <> 'активен' THEN
    SIGNAL SQLSTATE '45000'
      SET MESSAGE_TEXT = 'Получатель не имеет статуса "активен"';
  END IF;
  IF EXISTS (SELECT 1 FROM issue
              WHERE id_beneficiary = NEW.id_beneficiary
                AND issue_date = NEW.issue_date
                AND issue_type = NEW.issue_type) THEN
    SIGNAL SQLSTATE '45000'
      SET MESSAGE_TEXT = 'Выдача данного вида уже оформлена на эту дату';
  END IF;
END$$

USE `food_dept`$$
CREATE

TRIGGER `food_dept`.`after_issue_item_insert`
AFTER INSERT ON `food_dept`.`issue_item`
FOR EACH ROW
BEGIN
  UPDATE stock
     SET quantity = quantity - NEW.quantity
   WHERE id_product = NEW.id_product
     AND id_point = (SELECT id_point FROM issue WHERE id_issue = NEW.id_issue);
END$$

USE `food_dept`$$
CREATE

TRIGGER `food_dept`.`before_issue_item_insert`
BEFORE INSERT ON `food_dept`.`issue_item`
FOR EACH ROW
BEGIN
  DECLARE v_point INT;
  DECLARE v_qty DECIMAL(10,2);
  SELECT id_point INTO v_point FROM issue WHERE id_issue = NEW.id_issue;
  SELECT quantity INTO v_qty FROM stock
   WHERE id_point = v_point AND id_product = NEW.id_product;
  IF v_qty IS NULL OR v_qty < NEW.quantity THEN
    SIGNAL SQLSTATE '45000'
      SET MESSAGE_TEXT = 'Недостаточно продукта на остатке пункта питания';
  END IF;
END$$


DELIMITER ;

SET SQL_MODE=@OLD_SQL_MODE;
SET FOREIGN_KEY_CHECKS=@OLD_FOREIGN_KEY_CHECKS;
SET UNIQUE_CHECKS=@OLD_UNIQUE_CHECKS;
