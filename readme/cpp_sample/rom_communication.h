/*
 * ROM_PROTOCOLS.h
 *
 *  Created on: Aug 3, 2024
 *      Author: Pyae Soan Aung
 */

#ifndef _ROM_PROTOCOLS_H_
#define _ROM_PROTOCOLS_H_

/*****************************************************************************
 ** MCU or PC ?
 *****************************************************************************/
//#define MCU

/*****************************************************************************
 ** What PROTOCOL ? , General Macros .
 *****************************************************************************/
//define PROTOCOL_1
#define PROTOCOL_2
//#define PROTOCOL_3

#define ROM_UNUSED(x) ((void)(x))

/*****************************************************************************
 ** C Headers or C++ Headers ?
 *****************************************************************************/
#ifdef MCU
	//# include MCU specific headers
#else
	#include <cstdint>
	#include <cstring>
#endif

/*****************************************************************************
 ** Implementation for PROTOCOL_1
 *****************************************************************************/
#ifdef PROTOCOL_1
	typedef struct {
		int16_t right_actual_rpm;
		int16_t left_actual_rpm;
		int32_t right_encoder_count;
		int32_t left_encoder_count;
		int16_t volt;
		float ampere;
		int16_t e1234567;
		int16_t checksum;
	} MCU_DATA;

	typedef struct {
		int16_t right_desire_rpm;
		int16_t left_desire_rpm;
		int16_t e1234567;
		int16_t checksum;
	} PC_DATA;

	struct e1234567_status {
		_Bool estop_status;
		_Bool led1_status;
		_Bool led2_status;
		_Bool led3_status;
		_Bool led4_status;
		_Bool led5_status;
		_Bool led6_status;
		_Bool led7_status;
	};
/* PROTOCOL_1 */
// MCU2PC [ rar lar rec lec reserve e1234567 vol ampere crc_check "\r" "\n" ]
//checksum မှာ float တန်ဖိုးထည့်မပေါင်းပါ။
// PC2MCU [ rdr ldr reserve e1234567 crc_check "\r" "\n" ]
#endif

/*****************************************************************************
 ** Implementation for PROTOCOL_2
 *****************************************************************************/
#ifdef PROTOCOL_2

typedef struct {
		int16_t right_actual_rpm;
		int16_t left_actual_rpm;
		int32_t right_encoder_count;
		int32_t left_encoder_count;
		int16_t led1;
		int16_t led2;
		int16_t led3;
		int16_t led4;
		int16_t gpio1;
		int16_t gpio2;
		int16_t gpio3;
		int16_t gpio4;
		int16_t adc1;
		int16_t adc2;
		int16_t estop_status;
		int16_t emergency_shutdown;
		int16_t bump1;
		float temperature;
		float volt;
		float ampere;
		float cliff;
		float ir;
		float imu_z_velocity;
		float imu_z_heading;
		int32_t checksum;

	} MCU_DATA;

	typedef struct {
		int16_t right_desire_rpm;
		int16_t left_desire_rpm;
		int16_t led1;
		int16_t led2;
		int16_t led3;
		int16_t led4;
		int16_t gpio1;
		int16_t gpio2;
		int16_t gpio3;
		int16_t gpio4;
		int16_t adc1;
		int16_t adc2;
		int16_t estop_status;
		int16_t emergency_shutdown;
		int32_t checksum;
	} PC_DATA;

int32_t calculateChecksumForMcuData(const MCU_DATA *data) {

	int32_t checksum = data->right_actual_rpm+
			data->left_actual_rpm+
			data->right_encoder_count+
			data->left_encoder_count+
			data->led1+
			data->led2+
			data->led3+
			data->led4+
			data->gpio1+
			data->gpio2+
			data->gpio3+
			data->gpio4+
			data->adc1+
			data->adc2+
			data->estop_status+
			data->emergency_shutdown+
			data->bump1;

	return checksum;
}

int32_t calculateChecksumForPcData(const PC_DATA *data)  //passed by pointer
{
	int32_t checksum = data->right_desire_rpm+
			data->left_desire_rpm+
			data->led1+
			data->led2+
			data->led3+
			data->led4+
			data->gpio1+
			data->gpio2+
			data->gpio3+
			data->gpio4+
			data->adc1+
			data->adc2+
			data->estop_status+
			data->emergency_shutdown;
	return checksum;
}


#endif

/*****************************************************************************
 ** Implementation for PROTOCOL_3
 *****************************************************************************/
#ifdef PROTOCOL_3
#endif

#endif /* _ROM_PROTOCOLS_H_ */