from flask import Flask, jsonify, request, Response
from prometheus_client import Counter, Histogram, generate_latest, CONTENT_TYPE_LATEST
import random
import time


app = Flask(__name__)


# ==========================
# Prometheus Metrics
# ==========================


orders_completed_total = Counter(
    "orders_completed_total",
    "Total successful orders processed"
)


orders_failed_total = Counter(
    "orders_failed_total",
    "Total failed orders"
)


order_processing_time_seconds = Histogram(
    "order_processing_time_seconds",
    "Order processing duration"
)



# ==========================
# Order API
# ==========================


@app.route("/orders", methods=["POST"])
def create_order():

    start_time = time.time()


    try:

        data = request.json


        order_id = data.get("order_id")


        # Simulate processing time

        time.sleep(random.randint(1,3))


        # Simulate random failures

        failure_type = random.choice(
            [
                None,
                None,
                None,
                "inventory",
                "database",
                "payment",
                "shipping"
            ]
        )


        # =====================
        # Failure Responses
        # =====================


        if failure_type == "inventory":

            orders_failed_total.inc()

            return jsonify({

                "status": "failed",
                "error_code": "INVENTORY_UNAVAILABLE",
                "message": "Product is out of stock",
                "order_id": order_id

            }), 400



        if failure_type == "database":

            orders_failed_total.inc()

            return jsonify({

                "status": "failed",
                "error_code": "DATABASE_ERROR",
                "message": "Unable to save order. Database connection failed",
                "order_id": order_id

            }), 500




        if failure_type == "payment":

            orders_failed_total.inc()

            return jsonify({

                "status": "failed",
                "error_code": "PAYMENT_FAILED",
                "message": "Payment confirmation failed",
                "order_id": order_id

            }), 402




        if failure_type == "shipping":

            orders_failed_total.inc()

            return jsonify({

                "status": "failed",
                "error_code": "SHIPPING_API_ERROR",
                "message": "Shipping provider unavailable",
                "order_id": order_id

            }), 503




        # =====================
        # Successful Order
        # =====================


        orders_completed_total.inc()


        return jsonify({

            "status": "success",
            "message": "Order processed successfully",
            "order_id": order_id,
            "payment_status": "completed",
            "shipping_status": "created"

        }), 201



    finally:


        duration = time.time() - start_time

        order_processing_time_seconds.observe(duration)





# ==========================
# Prometheus Endpoint
# ==========================


@app.route("/metrics")
def metrics():

    return Response(

        generate_latest(),

        mimetype=CONTENT_TYPE_LATEST

    )





if __name__ == "__main__":

    app.run(

        host="0.0.0.0",

        port=5000

    )