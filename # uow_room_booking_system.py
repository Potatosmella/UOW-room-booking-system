# uow_room_booking_system.py
import json
import os
from datetime import datetime, timedelta
from typing import Dict, List, Optional

# File paths for persistence
USERS_FILE = "users.json"
ROOMS_FILE = "rooms.json"
BOOKINGS_FILE = "bookings.json"

class User:
    def __init__(self, user_id: str, name: str, role: str, email: str):
        self.user_id = user_id
        self.name = name
        self.role = role.lower()  # 'staff' or 'student'
        self.email = email

class Room:
    def __init__(self, room_id: str, name: str, capacity: int, price_per_hour: float,
                 available: bool = False, promo_code: str = None):
        self.room_id = room_id
        self.name = name
        self.capacity = capacity
        self.price_per_hour = price_per_hour
        self.available = available
        self.promo_code = promo_code
        self.created_at = datetime.now().isoformat()

    def to_dict(self):
        return self.__dict__

class Booking:
    def __init__(self, booking_id: str, student_id: str, room_id: str,
                 start_time: str, end_time: str, total_price: float):
        self.booking_id = booking_id
        self.student_id = student_id
        self.room_id = room_id
        self.start_time = start_time
        self.end_time = end_time
        self.total_price = total_price
        self.status = "confirmed"  # confirmed, cancelled, modified
        self.created_at = datetime.now().isoformat()

    def to_dict(self):
        return self.__dict__

class UOWRoomBookingSystem:
    def __init__(self):
        self.users: Dict[str, User] = {}
        self.rooms: Dict[str, Room] = {}
        self.bookings: Dict[str, Booking] = {}
        self.current_user: Optional[User] = None
        self.load_data()

    def load_data(self):
        """Load data from JSON files"""
        if os.path.exists(USERS_FILE):
            with open(USERS_FILE, 'r') as f:
                users_data = json.load(f)
                for uid, data in users_data.items():
                    self.users[uid] = User(**data)

        if os.path.exists(ROOMS_FILE):
            with open(ROOMS_FILE, 'r') as f:
                rooms_data = json.load(f)
                for rid, data in rooms_data.items():
                    self.rooms[rid] = Room(**data)

        if os.path.exists(BOOKINGS_FILE):
            with open(BOOKINGS_FILE, 'r') as f:
                bookings_data = json.load(f)
                for bid, data in bookings_data.items():
                    self.bookings[bid] = Booking(**data)

    def save_data(self):
        """Save all data to JSON files"""
        with open(USERS_FILE, 'w') as f:
            json.dump({uid: user.__dict__ for uid, user in self.users.items()}, f, indent=4)

        with open(ROOMS_FILE, 'w') as f:
            json.dump({rid: room.to_dict() for rid, room in self.rooms.items()}, f, indent=4)

        with open(BOOKINGS_FILE, 'w') as f:
            json.dump({bid: booking.to_dict() for bid, booking in self.bookings.items()}, f, indent=4)

    # ====================== AUTHENTICATION ======================
    def register_user(self, user_id: str, name: str, role: str, email: str):
        if user_id in self.users:
            print("User ID already exists!")
            return False
        if role.lower() not in ['staff', 'student']:
            print("Role must be 'staff' or 'student'")
            return False
        self.users[user_id] = User(user_id, name, role.lower(), email)
        self.save_data()
        print(f"User {name} registered successfully as {role}!")
        return True

    def login(self, user_id: str):
        if user_id not in self.users:
            print("Invalid User ID!")
            return False
        self.current_user = self.users[user_id]
        print(f"\nLogin successful! Welcome, {self.current_user.name} ({self.current_user.role.upper()})")
        return True

    def logout(self):
        if self.current_user:
            print(f"Goodbye, {self.current_user.name}!")
            self.current_user = None

    # ====================== STAFF FUNCTIONS ======================
    def create_room(self, name: str, capacity: int, price_per_hour: float):
        if not self.current_user or self.current_user.role != 'staff':
            print("Only staff can create rooms!")
            return None
        room_id = f"R{len(self.rooms) + 1001}"
        room = Room(room_id, name, capacity, price_per_hour, available=False)
        self.rooms[room_id] = room
        self.save_data()
        print(f"Room {room_id} - {name} created successfully!")
        return room_id

    def launch_room(self, room_id: str):
        if not self.current_user or self.current_user.role != 'staff':
            print("Only staff can launch rooms!")
            return
        if room_id not in self.rooms:
            print("Room not found!")
            return
        self.rooms[room_id].available = True
        self.save_data()
        print(f"Room {room_id} is now launched and available for booking!")

    def update_room(self, room_id: str, **kwargs):
        if not self.current_user or self.current_user.role != 'staff':
            print("Only staff can update rooms!")
            return
        if room_id not in self.rooms:
            print("Room not found!")
            return
        room = self.rooms[room_id]
        for key, value in kwargs.items():
            if hasattr(room, key):
                setattr(room, key, value)
        self.save_data()
        print(f"Room {room_id} updated successfully!")

    def delete_room(self, room_id: str):
        if not self.current_user or self.current_user.role != 'staff':
            print("Only staff can delete rooms!")
            return
        if room_id not in self.rooms:
            print("Room not found!")
            return
        # Check if room has active bookings
        for booking in self.bookings.values():
            if booking.room_id == room_id and booking.status == "confirmed":
                print("Cannot delete room: It has active bookings!")
                return
        del self.rooms[room_id]
        self.save_data()
        print(f"Room {room_id} deleted successfully!")

    # ====================== STUDENT FUNCTIONS ======================
    def view_available_rooms(self):
        if not self.current_user or self.current_user.role != 'student':
            print("Only students can view available rooms!")
            return
        print("\n=== Available Rooms ===")
        found = False
        for room in self.rooms.values():
            if room.available:
                print(f"Room ID: {room.room_id} | Name: {room.name} | "
                      f"Capacity: {room.capacity} | Price/hour: ${room.price_per_hour:.2f}")
                if room.promo_code:
                    print(f"  Promo Code: {room.promo_code}")
                found = True
        if not found:
            print("No rooms available at the moment.")

    def make_booking(self, room_id: str, start_time: str, end_time: str):
        if not self.current_user or self.current_user.role != 'student':
            print("Only students can make bookings!")
            return None

        if room_id not in self.rooms or not self.rooms[room_id].available:
            print("Room not available or does not exist!")
            return None

        try:
            start = datetime.fromisoformat(start_time)
            end = datetime.fromisoformat(end_time)
            if end <= start:
                print("End time must be after start time!")
                return None
            hours = (end - start).total_seconds() / 3600
            if hours <= 0:
                print("Invalid booking duration!")
                return None
        except ValueError:
            print("Invalid date/time format! Use YYYY-MM-DDTHH:MM")
            return None

        room = self.rooms[room_id]
        total_price = room.price_per_hour * hours

        booking_id = f"B{len(self.bookings) + 10001}"
        booking = Booking(booking_id, self.current_user.user_id, room_id, start_time, end_time, total_price)
        self.bookings[booking_id] = booking
        self.save_data()

        print(f"\nBooking successful! Booking ID: {booking_id}")
        print(f"Room: {room.name} | Duration: {hours:.1f} hours | Total: ${total_price:.2f}")
        return booking_id

    def view_my_bookings(self):
        if not self.current_user or self.current_user.role != 'student':
            print("Only students can view their bookings!")
            return
        print("\n=== My Bookings ===")
        found = False
        for booking in self.bookings.values():
            if booking.student_id == self.current_user.user_id and booking.status == "confirmed":
                room = self.rooms.get(booking.room_id)
                room_name = room.name if room else "Unknown"
                print(f"Booking ID: {booking.booking_id} | Room: {room_name} | "
                      f"{booking.start_time} to {booking.end_time} | Total: ${booking.total_price:.2f}")
                found = True
        if not found:
            print("You have no active bookings.")

    def cancel_booking(self, booking_id: str):
        if not self.current_user or self.current_user.role != 'student':
            print("Only students can cancel bookings!")
            return
        if booking_id not in self.bookings:
            print("Booking not found!")
            return
        booking = self.bookings[booking_id]
        if booking.student_id != self.current_user.user_id:
            print("You can only cancel your own bookings!")
            return
        booking.status = "cancelled"
        self.save_data()
        print(f"Booking {booking_id} has been cancelled successfully.")

    def modify_booking(self, booking_id: str, new_start: str = None, new_end: str = None):
        if not self.current_user or self.current_user.role != 'student':
            print("Only students can modify bookings!")
            return
        if booking_id not in self.bookings:
            print("Booking not found!")
            return
        booking = self.bookings[booking_id]
        if booking.student_id != self.current_user.user_id:
            print("You can only modify your own bookings!")
            return

        room = self.rooms.get(booking.room_id)
        if not room:
            print("Room not found!")
            return

        try:
            if new_start:
                start = datetime.fromisoformat(new_start)
            else:
                start = datetime.fromisoformat(booking.start_time)
            if new_end:
                end = datetime.fromisoformat(new_end)
            else:
                end = datetime.fromisoformat(booking.end_time)

            hours = (end - start).total_seconds() / 3600
            new_price = room.price_per_hour * hours

            booking.start_time = new_start or booking.start_time
            booking.end_time = new_end or booking.end_time
            booking.total_price = new_price
            booking.status = "modified"

            self.save_data()
            print(f"Booking {booking_id} modified successfully!")
            print(f"New time: {booking.start_time} to {booking.end_time}")
            print(f"New total price: ${new_price:.2f}")
        except ValueError:
            print("Invalid date/time format!")

    # ====================== MAIN MENU ======================
    def show_menu(self):
        if not self.current_user:
            print("\n=== UOW Room Booking System ===")
            print("1. Register")
            print("2. Login")
            print("3. Exit")
            return

        print(f"\n=== UOW Room Booking System - {self.current_user.name} ({self.current_user.role.upper()}) ===")
        if self.current_user.role == 'staff':
            print("1. Create Room")
            print("2. Launch Room")
            print("3. Update Room")
            print("4. Delete Room")
            print("5. View All Rooms")
            print("6. Logout")
        else:  # student
            print("1. View Available Rooms")
            print("2. Make Booking")
            print("3. View My Bookings")
            print("4. Modify Booking")
            print("5. Cancel Booking")
            print("6. Logout")

    def run(self):
        print("Welcome to UOW Room Booking System Prototype!")

        # Pre-populate some test data
        if not self.users:
            self.register_user("S001", "Alice Tan", "student", "alice@uow.edu.au")
            self.register_user("S002", "Bob Lim", "student", "bob@uow.edu.au")
            self.register_user("F001", "Dr. Sarah Chen", "staff", "sarah.chen@uow.edu.au")

        if not self.rooms:
            self.current_user = self.users["F001"]
            self.create_room("Lecture Hall A", 150, 50.0)
            self.create_room("Tutorial Room B", 30, 25.0)
            self.create_room("Conference Room C", 20, 40.0)
            self.launch_room("R1001")
            self.launch_room("R1002")
            self.current_user = None

        while True:
            self.show_menu()
            choice = input("\nEnter your choice: ").strip()

            if not self.current_user:
                if choice == "1":
                    uid = input("Enter User ID (e.g. S001): ")
                    name = input("Enter Full Name: ")
                    role = input("Enter Role (staff/student): ")
                    email = input("Enter Email: ")
                    self.register_user(uid, name, role, email)
                elif choice == "2":
                    uid = input("Enter User ID: ")
                    self.login(uid)
                elif choice == "3":
                    print("Thank you for using UOW Room Booking System!")
                    break
                else:
                    print("Invalid choice!")
            else:
                if self.current_user.role == 'staff':
                    if choice == "1":
                        name = input("Room Name: ")
                        cap = int(input("Capacity: "))
                        price = float(input("Price per hour ($): "))
                        self.create_room(name, cap, price)
                    elif choice == "2":
                        rid = input("Enter Room ID to launch: ")
                        self.launch_room(rid)
                    elif choice == "3":
                        rid = input("Enter Room ID: ")
                        print("Leave blank for fields you don't want to change.")
                        name = input("New Name (or press Enter): ") or None
                        cap = input("New Capacity: ") or None
                        price = input("New Price per hour: ") or None
                        promo = input("New Promo Code: ") or None
                        kwargs = {}
                        if name: kwargs['name'] = name
                        if cap: kwargs['capacity'] = int(cap)
                        if price: kwargs['price_per_hour'] = float(price)
                        if promo: kwargs['promo_code'] = promo
                        self.update_room(rid, **kwargs)
                    elif choice == "4":
                        rid = input("Enter Room ID to delete: ")
                        self.delete_room(rid)
                    elif choice == "5":
                        print("\nAll Rooms:")
                        for r in self.rooms.values():
                            status = "Available" if r.available else "Not Launched"
                            print(f"{r.room_id} | {r.name} | Cap: {r.capacity} | ${r.price_per_hour}/hr | {status}")
                    elif choice == "6":
                        self.logout()
                    else:
                        print("Invalid choice!")
                else:  # student
                    if choice == "1":
                        self.view_available_rooms()
                    elif choice == "2":
                        self.view_available_rooms()
                        rid = input("\nEnter Room ID to book: ")
                        start = input("Start time (YYYY-MM-DDTHH:MM): ")
                        end = input("End time (YYYY-MM-DDTHH:MM): ")
                        self.make_booking(rid, start, end)
                    elif choice == "3":
                        self.view_my_bookings()
                    elif choice == "4":
                        self.view_my_bookings()
                        bid = input("\nEnter Booking ID to modify: ")
                        new_start = input("New Start time (or press Enter to keep): ") or None
                        new_end = input("New End time (or press Enter to keep): ") or None
                        self.modify_booking(bid, new_start, new_end)
                    elif choice == "5":
                        self.view_my_bookings()
                        bid = input("\nEnter Booking ID to cancel: ")
                        self.cancel_booking(bid)
                    elif choice == "6":
                        self.logout()
                    else:
                        print("Invalid choice!")


if __name__ == "__main__":
    system = UOWRoomBookingSystem()
    system.run()