# Использовал нейросеть

from sqlalchemy import create_engine, Column, Integer, String, Float, Date, ForeignKey
from sqlalchemy.orm import relationship, sessionmaker
from sqlalchemy.ext.declarative import declarative_base
from datetime import date
import sqlalchemy
from sqlalchemy import create_engine, text
from sqlalchemy.orm import sessionmaker
from models import Base, Publisher, Book, Shop, Stock, Sale

# 1

Base = declarative_base()

class Publisher(Base):
    __tablename__ = 'publisher'
    
    id = Column(Integer, primary_key=True)
    name = Column(String(100), nullable=False)
    
    books = relationship("Book", back_populates="publisher")

class Book(Base):
    __tablename__ = 'book'
    
    id = Column(Integer, primary_key=True)
    title = Column(String(200), nullable=False)
    id_publisher = Column(Integer, ForeignKey('publisher.id'))
    
    publisher = relationship("Publisher", back_populates="books")
    stocks = relationship("Stock", back_populates="book")

class Shop(Base):
    __tablename__ = 'shop'
    
    id = Column(Integer, primary_key=True)
    name = Column(String(100), nullable=False)
    
    stocks = relationship("Stock", back_populates="shop")

class Stock(Base):
    __tablename__ = 'stock'
    
    id = Column(Integer, primary_key=True)
    id_book = Column(Integer, ForeignKey('book.id'))
    id_shop = Column(Integer, ForeignKey('shop.id'))
    count = Column(Integer)
    
    book = relationship("Book", back_populates="stocks")
    shop = relationship("Shop", back_populates="stocks")
    sales = relationship("Sale", back_populates="stock")

class Sale(Base):
    __tablename__ = 'sale'
    
    id = Column(Integer, primary_key=True)
    price = Column(Float, nullable=False)
    date_sale = Column(Date, default=date.today)
    id_stock = Column(Integer, ForeignKey('stock.id'))
    count = Column(Integer)
    
    stock = relationship("Stock", back_populates="sales")



# 2


# Настройка подключения к PostgreSQL
DB_NAME = 'database_name'
DB_USER = 'username'
DB_PASSWORD = 'password'
DB_HOST = 'localhost'
DB_PORT = '5432'

DATABASE_URL = f"postgresql://{DB_USER}:{DB_PASSWORD}@{DB_HOST}:{DB_PORT}/{DB_NAME}"

# Создание движка и сессии
engine = create_engine(DATABASE_URL)
Session = sessionmaker(bind=engine)
session = Session()

def get_publisher_sales(publisher_input):
    """
    Функция для поиска продаж книг указанного издателя
    """
    # Определяем, является ли ввод числом (ID) или строкой (имя)
    try:
        publisher_id = int(publisher_input)
        publisher_condition = Publisher.id == publisher_id
    except ValueError:
        publisher_condition = Publisher.name.ilike(f"%{publisher_input}%")
    
    # Запрос для получения данных о продажах
    query = (
        session.query(
            Book.title.label("book_title"),
            Shop.name.label("shop_name"),
            Sale.price,
            Sale.date_sale
        )
        .select_from(Publisher)
        .join(Book, Publisher.id == Book.id_publisher)
        .join(Stock, Book.id == Stock.id_book)
        .join(Shop, Stock.id_shop == Shop.id)
        .join(Sale, Stock.id == Sale.id_stock)
        .filter(publisher_condition)
        .order_by(Sale.date_sale.desc())
    )
    
    return query.all()

def main():
    # Запрос имени или ID издателя у пользователя
    publisher_input = input("Введите имя или ID издателя: ").strip()
    
    # Получаем результаты
    results = get_publisher_sales(publisher_input)
    
    if not results:
        print("Не найдено продаж для указанного издателя.")
        return
    
    # Выводим результаты в табличном формате
    print("\nРезультаты поиска:")
    print("-" * 80)
    print(f"{'Название книги':<30} | {'Магазин':<15} | {'Цена':<8} | {'Дата продажи':<12}")
    print("-" * 80)
    
    for book_title, shop_name, price, date_sale in results:
        # Форматируем дату в нужный формат
        formatted_date = date_sale.strftime("%d-%m-%Y")
        print(f"{book_title:<30} | {shop_name:<15} | {price:<8} | {formatted_date:<12}")

if __name__ == "__main__":
    main()